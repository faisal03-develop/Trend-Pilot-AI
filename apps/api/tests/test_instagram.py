from __future__ import annotations

import io
import uuid

import httpx
import pytest
import respx
from app.core.config import settings
from app.core.security import decrypt_secret
from app.integrations.social.base import (
    OAuthTokens,
    SocialAmbiguousError,
    SocialAuthError,
    SocialIntegrationError,
    SocialRateLimitError,
)
from app.integrations.social.instagram import InstagramPublisher
from app.integrations.social.media import to_instagram_jpeg, validate_public_media_url
from app.integrations.storage.local import LocalStorageBackend
from app.modules.media.models import MediaAsset
from app.modules.publishing.service import PublishingService
from app.modules.social_accounts.models import SocialAccount
from app.modules.social_accounts.repository import SocialAccountRepository
from app.modules.social_accounts.service import SocialAccountService
from PIL import Image

INSTAGRAM_USER_ID = "17841400000000000"


def _png(width: int = 1200, height: int = 300) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGBA", (width, height), (20, 120, 200, 180)).save(buffer, format="PNG")
    return buffer.getvalue()


@pytest.fixture
def instagram_settings(monkeypatch):
    monkeypatch.setattr(settings, "instagram_app_id", "990602627938098")
    monkeypatch.setattr(settings, "instagram_app_secret", "test-instagram-secret")
    monkeypatch.setattr(
        settings,
        "instagram_redirect_uri",
        "http://localhost:8000/api/v1/integrations/instagram/callback/redirect",
    )
    monkeypatch.setattr(settings, "instagram_api_version", "v27.0")
    monkeypatch.setattr(
        settings,
        "instagram_scopes",
        ["instagram_business_basic", "instagram_business_content_publish"],
    )


def test_instagram_authorization_url_uses_instagram_login(instagram_settings):
    url = InstagramPublisher().authorization_url(state="signed-state", code_challenge="unused")

    assert url.startswith("https://www.instagram.com/oauth/authorize?")
    assert "client_id=990602627938098" in url
    assert "response_type=code" in url
    assert "state=signed-state" in url
    assert "enable_fb_login=false" in url
    assert "instagram_business_content_publish" in url


@pytest.mark.asyncio
async def test_instagram_exchange_code_returns_long_lived_token(instagram_settings):
    with respx.mock(assert_all_called=True) as router:
        router.post("https://api.instagram.com/oauth/access_token").mock(
            return_value=httpx.Response(
                200,
                json={
                    "data": [
                        {
                            "access_token": "short-lived-token",
                            "user_id": INSTAGRAM_USER_ID,
                            "permissions": ("instagram_business_basic,instagram_business_content_publish"),
                        }
                    ]
                },
            )
        )
        router.get("https://graph.instagram.com/access_token").mock(
            return_value=httpx.Response(
                200,
                json={
                    "access_token": "long-lived-token",
                    "token_type": "bearer",
                    "expires_in": 5_183_944,
                },
            )
        )

        async with httpx.AsyncClient() as client:
            tokens = await InstagramPublisher(client=client).exchange_code(
                code="authorization-code", code_verifier="unused"
            )

    assert tokens.access_token == "long-lived-token"
    assert tokens.refresh_token == "long-lived-token"
    assert tokens.expires_in == 5_183_944
    assert "instagram_business_basic" in (tokens.scope or "")


@pytest.mark.asyncio
async def test_instagram_profile_uses_instagram_scoped_user_id(instagram_settings):
    with respx.mock(assert_all_called=True) as router:
        router.get("https://graph.instagram.com/v27.0/me").mock(
            return_value=httpx.Response(
                200,
                json={
                    "user_id": INSTAGRAM_USER_ID,
                    "id": "app-scoped-id",
                    "username": "trendpilot",
                    "name": "TrendPilot",
                    "account_type": "BUSINESS",
                    "profile_picture_url": "https://cdn.example.com/avatar.jpg",
                },
            )
        )

        async with httpx.AsyncClient() as client:
            profile = await InstagramPublisher(client=client).fetch_profile("token")

    assert profile.external_account_id == INSTAGRAM_USER_ID
    assert profile.display_name == "TrendPilot"
    assert profile.account_type == "BUSINESS"
    assert profile.meta["username"] == "trendpilot"


@pytest.mark.asyncio
async def test_instagram_publish_image_creates_container_then_publishes(instagram_settings):
    with respx.mock(assert_all_called=True) as router:
        container_route = router.post(f"https://graph.instagram.com/v27.0/{INSTAGRAM_USER_ID}/media").mock(
            return_value=httpx.Response(200, json={"id": "container-1"})
        )
        router.get("https://graph.instagram.com/v27.0/container-1", params={"fields": "status_code"}).mock(
            return_value=httpx.Response(200, json={"status_code": "FINISHED"})
        )
        router.post(f"https://graph.instagram.com/v27.0/{INSTAGRAM_USER_ID}/media_publish").mock(
            return_value=httpx.Response(200, json={"id": "media-1"})
        )
        router.get("https://graph.instagram.com/v27.0/media-1").mock(
            return_value=httpx.Response(200, json={"permalink": "https://www.instagram.com/p/abc/"})
        )

        async with httpx.AsyncClient() as client:
            result = await InstagramPublisher(client=client).publish_image_url(
                access_token="token",
                author_urn=INSTAGRAM_USER_ID,
                text="A practical post about AI agents",
                image_url="https://cdn.example.com/post.jpg",
                idempotency_key="job-key",
            )

    assert result.external_post_id == "media-1"
    assert result.post_url == "https://www.instagram.com/p/abc/"
    assert result.meta["container_id"] == "container-1"
    body = container_route.calls.last.request.content.decode()
    assert "image_url=https%3A%2F%2Fcdn.example.com%2Fpost.jpg" in body
    assert "caption=A+practical+post+about+AI+agents" in body


@pytest.mark.asyncio
async def test_instagram_publish_timeout_is_ambiguous(instagram_settings):
    with respx.mock(assert_all_called=True) as router:
        router.post(f"https://graph.instagram.com/v27.0/{INSTAGRAM_USER_ID}/media").mock(
            return_value=httpx.Response(200, json={"id": "container-1"})
        )
        router.get("https://graph.instagram.com/v27.0/container-1", params={"fields": "status_code"}).mock(
            return_value=httpx.Response(200, json={"status_code": "FINISHED"})
        )
        router.post(f"https://graph.instagram.com/v27.0/{INSTAGRAM_USER_ID}/media_publish").mock(
            side_effect=httpx.ReadTimeout("timed out")
        )

        with pytest.raises(SocialAmbiguousError):
            async with httpx.AsyncClient() as client:
                await InstagramPublisher(client=client).publish_image_url(
                    access_token="token",
                    author_urn=INSTAGRAM_USER_ID,
                    text="caption",
                    image_url="https://cdn.example.com/post.jpg",
                    idempotency_key="job-key",
                )


@pytest.mark.asyncio
async def test_instagram_failed_container_is_not_published(instagram_settings):
    with respx.mock(assert_all_called=True) as router:
        router.post(f"https://graph.instagram.com/v27.0/{INSTAGRAM_USER_ID}/media").mock(
            return_value=httpx.Response(200, json={"id": "container-1"})
        )
        router.get("https://graph.instagram.com/v27.0/container-1", params={"fields": "status_code"}).mock(
            return_value=httpx.Response(200, json={"status_code": "ERROR"})
        )

        with pytest.raises(SocialIntegrationError, match="failed"):
            async with httpx.AsyncClient() as client:
                await InstagramPublisher(client=client).publish_image_url(
                    access_token="token",
                    author_urn=INSTAGRAM_USER_ID,
                    text="caption",
                    image_url="https://cdn.example.com/post.jpg",
                    idempotency_key="job-key",
                )


@pytest.mark.asyncio
async def test_instagram_invalid_token_is_an_auth_error(instagram_settings):
    with respx.mock(assert_all_called=True) as router:
        router.get("https://graph.instagram.com/v27.0/me").mock(
            return_value=httpx.Response(
                400,
                json={"error": {"code": 190, "message": "Invalid OAuth access token"}},
            )
        )

        with pytest.raises(SocialAuthError):
            async with httpx.AsyncClient() as client:
                await InstagramPublisher(client=client).fetch_profile("expired-token")


@pytest.mark.asyncio
async def test_instagram_rate_limit_is_retryable(instagram_settings):
    with respx.mock(assert_all_called=True) as router:
        router.post(f"https://graph.instagram.com/v27.0/{INSTAGRAM_USER_ID}/media").mock(
            return_value=httpx.Response(
                429,
                headers={"Retry-After": "30"},
                json={"error": {"code": 4, "message": "Application request limit reached"}},
            )
        )

        with pytest.raises(SocialRateLimitError) as exc:
            async with httpx.AsyncClient() as client:
                await InstagramPublisher(client=client).publish_image_url(
                    access_token="token",
                    author_urn=INSTAGRAM_USER_ID,
                    text="caption",
                    image_url="https://cdn.example.com/post.jpg",
                    idempotency_key="job-key",
                )

    assert exc.value.retry_after_seconds == 30


@pytest.mark.asyncio
async def test_instagram_rejects_text_only_posts(instagram_settings):
    with pytest.raises(SocialIntegrationError, match="text-only"):
        await InstagramPublisher().publish_text(
            access_token="token",
            author_urn=INSTAGRAM_USER_ID,
            text="caption",
            idempotency_key="job-key",
        )


def test_instagram_images_are_converted_to_jpeg_and_cropped():
    converted = to_instagram_jpeg(_png(1200, 300))

    with Image.open(io.BytesIO(converted)) as image:
        assert image.format == "JPEG"
        assert image.mode == "RGB"
        assert image.width / image.height <= 1.91
        assert max(image.size) <= 1440


def test_instagram_rejects_non_public_media_urls():
    assert validate_public_media_url("https://cdn.example.com/post.jpg")
    with pytest.raises(SocialIntegrationError):
        validate_public_media_url("http://localhost:8000/media-files/post.jpg")
    with pytest.raises(SocialIntegrationError):
        validate_public_media_url("https://127.0.0.1/post.jpg")


def _mock_instagram_oauth(router: respx.Router, user_id: str, username: str) -> None:
    router.post("https://api.instagram.com/oauth/access_token").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": [
                    {
                        "access_token": f"short-lived-{user_id}",
                        "user_id": user_id,
                        "permissions": ("instagram_business_basic,instagram_business_content_publish"),
                    }
                ]
            },
        )
    )
    router.get("https://graph.instagram.com/access_token").mock(
        return_value=httpx.Response(
            200,
            json={
                "access_token": f"long-lived-{user_id}",
                "token_type": "bearer",
                "expires_in": 5_183_944,
            },
        )
    )
    router.get("https://graph.instagram.com/v27.0/me").mock(
        return_value=httpx.Response(
            200,
            json={
                "user_id": user_id,
                "username": username,
                "name": username.title(),
                "account_type": "BUSINESS",
            },
        )
    )


@pytest.mark.asyncio
async def test_instagram_oauth_callback_connects_account(auth, client, instagram_settings):
    authorize = await client.get("/api/v1/integrations/instagram/authorize", headers=auth["headers"])
    assert authorize.status_code == 200, authorize.text
    state = authorize.json()["state"]

    with respx.mock(assert_all_called=True) as router:
        _mock_instagram_oauth(router, INSTAGRAM_USER_ID, "trendpilot")
        callback = await client.get(
            "/api/v1/integrations/instagram/callback",
            params={"code": "authorization-code", "state": state},
        )

    assert callback.status_code == 200, callback.text
    account = callback.json()["account"]
    assert account["platform"] == "instagram"
    assert account["external_account_id"] == INSTAGRAM_USER_ID
    assert account["status"] == "connected"
    assert account["capabilities"]["image_post"] is True
    assert account["capabilities"]["text_post"] is False
    assert set(account["scopes"]) == {
        "instagram_business_basic",
        "instagram_business_content_publish",
    }

    listed = await client.get("/api/v1/social-accounts?platform=instagram", headers=auth["headers"])
    assert listed.status_code == 200
    assert len(listed.json()) == 1


@pytest.mark.asyncio
async def test_instagram_credentials_are_scoped_per_account(auth, session_factory, instagram_settings):
    """Two accounts in a workspace must not collide on the credential key.

    The free plan limits connected accounts to one, so this exercises the
    storage layer directly instead of running OAuth twice.
    """

    workspace_id = uuid.UUID(auth["workspace_id"])
    async with session_factory() as session:
        accounts = [
            SocialAccount(
                workspace_id=workspace_id,
                platform="instagram",
                external_account_id=user_id,
                display_name=f"Account {index}",
                status="connected",
            )
            for index, user_id in enumerate(["17841400000000001", "17841400000000002"])
        ]
        session.add_all(accounts)
        await session.flush()

        service = SocialAccountService(session)
        for index, account in enumerate(accounts):
            await service._store_tokens(
                workspace_id,
                account.id,
                OAuthTokens(
                    access_token=f"access-token-{index}",
                    refresh_token=f"refresh-token-{index}",
                    expires_in=5_183_944,
                ),
            )
        await session.commit()

        repository = SocialAccountRepository(session)
        first = await repository.credential(workspace_id, accounts[0].id, "oauth_access_token")
        second = await repository.credential(workspace_id, accounts[1].id, "oauth_access_token")

    assert first is not None and second is not None
    assert first.id != second.id
    assert first.social_account_id == accounts[0].id
    assert second.social_account_id == accounts[1].id
    assert decrypt_secret(first.encrypted_value) == "access-token-0"
    assert decrypt_secret(second.encrypted_value) == "access-token-1"


@pytest.mark.asyncio
async def test_instagram_refreshes_token_before_expiry(auth, session_factory, instagram_settings):
    """Instagram long-lived tokens must be refreshed before they expire."""

    workspace_id = uuid.UUID(auth["workspace_id"])
    async with session_factory() as session:
        account = SocialAccount(
            workspace_id=workspace_id,
            platform="instagram",
            external_account_id="17841400000000009",
            display_name="Expiring account",
            status="connected",
        )
        session.add(account)
        await session.flush()

        service = SocialAccountService(session)
        await service._store_tokens(
            workspace_id,
            account.id,
            OAuthTokens(
                access_token="old-token",
                refresh_token="old-token",
                # Inside the seven-day proactive refresh window.
                expires_in=3600,
            ),
        )
        await session.commit()

        with respx.mock(assert_all_called=True) as router:
            router.get("https://graph.instagram.com/refresh_access_token").mock(
                return_value=httpx.Response(
                    200,
                    json={
                        "access_token": "new-token",
                        "token_type": "bearer",
                        "expires_in": 5_183_944,
                    },
                )
            )
            token = await service.access_token(account)

        assert token == "new-token"
        stored = await SocialAccountRepository(session).credential(workspace_id, account.id, "oauth_access_token")
        assert stored is not None
        assert decrypt_secret(stored.encrypted_value) == "new-token"


@pytest.mark.asyncio
async def test_instagram_media_preparation_stores_public_jpeg(session_factory, tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "storage_provider", "local")
    monkeypatch.setattr(settings, "storage_local_path", str(tmp_path))
    monkeypatch.setattr(settings, "storage_public_base_url", "https://cdn.example.com/media")
    asset_id = uuid.uuid4()
    workspace_id = uuid.uuid4()
    asset = MediaAsset(
        id=asset_id,
        workspace_id=workspace_id,
        media_type="image",
        filename="post.png",
        mime_type="image/png",
        storage_provider="local",
        storage_key="media/post.png",
        status="ready",
    )

    async with session_factory() as session:
        url = await PublishingService(session)._prepare_instagram_image_url(asset, _png())

    key = f"instagram/{workspace_id}/{asset_id}.jpg"
    assert url == f"https://cdn.example.com/media/{key}"
    stored = await LocalStorageBackend(root=str(tmp_path), base_url="https://cdn.example.com/media").get(key)
    with Image.open(io.BytesIO(stored)) as image:
        assert image.format == "JPEG"
