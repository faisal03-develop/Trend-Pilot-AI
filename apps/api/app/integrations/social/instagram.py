"""Instagram API with Instagram Login adapter.

Docs:
- Business Login: https://developers.facebook.com/docs/instagram-platform/instagram-api-with-instagram-login/business-login
- Content publishing: https://developers.facebook.com/docs/instagram-platform/content-publishing

This adapter uses Instagram professional-account tokens (not Facebook Page
tokens). Publishing requires a public HTTPS JPEG image, so the publishing
service prepares and stores the image before calling ``publish_image_url``.
Instagram has no idempotency header; timeouts and 5xx responses during
``media_publish`` are therefore ambiguous and are never blind-retried.
"""

from __future__ import annotations

import asyncio
from typing import Any
from urllib.parse import urlencode

import httpx

from app.core.config import settings
from app.core.logging import get_logger
from app.integrations.social.base import (
    AccountProfile,
    OAuthTokens,
    PublishResult,
    SocialAmbiguousError,
    SocialAuthError,
    SocialIntegrationError,
    SocialPublisher,
    SocialRateLimitError,
    SocialTransientError,
)

logger = get_logger(__name__)

AUTHORIZE_URL = "https://www.instagram.com/oauth/authorize"
TOKEN_URL = "https://api.instagram.com/oauth/access_token"
LONG_LIVED_TOKEN_URL = "https://graph.instagram.com/access_token"
REFRESH_TOKEN_URL = "https://graph.instagram.com/refresh_access_token"
GRAPH_BASE_URL = "https://graph.instagram.com"

RATE_LIMIT_CODES = {4, 17, 32, 613, 80007}
AUTH_ERROR_CODES = {102, 190}
CONTAINER_READY_CODES = {"FINISHED", "PUBLISHED"}
CONTAINER_FAILED_CODES = {"ERROR", "EXPIRED"}


class InstagramPublisher(SocialPublisher):
    platform = "instagram"
    requires_image = True
    requires_public_media_url = True
    max_text_length = 2200

    def __init__(self, client: httpx.AsyncClient | None = None, timeout: float = 30.0) -> None:
        self._client = client
        self.timeout = timeout

    @property
    def configured(self) -> bool:
        return bool(settings.instagram_app_id and settings.instagram_app_secret)

    @property
    def _api_base(self) -> str:
        return f"{GRAPH_BASE_URL}/{settings.instagram_api_version}"

    def authorization_url(self, *, state: str, code_challenge: str) -> str:
        # Instagram Login uses state for CSRF protection but does not support
        # PKCE, so code_challenge is intentionally unused.
        _ = code_challenge
        if not settings.instagram_app_id:
            raise SocialIntegrationError("INSTAGRAM_APP_ID is not configured")
        params = {
            "client_id": settings.instagram_app_id,
            "redirect_uri": settings.instagram_redirect_uri,
            "response_type": "code",
            "scope": ",".join(settings.instagram_scopes),
            "state": state,
            # This is the Instagram-only login path; hide the Facebook option.
            "enable_fb_login": "false",
        }
        return f"{AUTHORIZE_URL}?{urlencode(params)}"

    @staticmethod
    def _error_payload(response: httpx.Response) -> dict[str, Any]:
        try:
            data = response.json()
        except ValueError:
            return {}
        error = data.get("error")
        if isinstance(error, dict):
            return error
        return data

    @staticmethod
    def _error_message(response: httpx.Response, error: dict[str, Any]) -> str:
        message = (
            error.get("message") or error.get("error_user_msg") or error.get("error_message") or response.text[:500]
        )
        return str(message)

    @staticmethod
    def _request_id(response: httpx.Response) -> str | None:
        return response.headers.get("x-fb-request-id") or response.headers.get("x-fb-trace-id")

    async def _request(
        self,
        method: str,
        url: str,
        *,
        ambiguous_on_timeout: bool = False,
        auth_error: bool = False,
        **kwargs: Any,
    ) -> httpx.Response:
        owned = self._client is None
        client = self._client or httpx.AsyncClient(timeout=self.timeout)
        try:
            response = await client.request(method, url, **kwargs)
        except httpx.TimeoutException as exc:
            if ambiguous_on_timeout:
                raise SocialAmbiguousError("Instagram publish timed out; verify the account before retrying") from exc
            raise SocialTransientError("Instagram request timed out") from exc
        except httpx.HTTPError as exc:
            if ambiguous_on_timeout:
                raise SocialAmbiguousError(f"Instagram publish failed before a response: {exc}") from exc
            raise SocialTransientError(f"Instagram request failed: {exc}") from exc
        finally:
            if owned:
                await client.aclose()

        if response.status_code < 400:
            return response

        error = self._error_payload(response)
        code = error.get("code")
        message = self._error_message(response, error)
        request_id = self._request_id(response)
        if response.status_code == 429 or code in RATE_LIMIT_CODES:
            try:
                retry_after = int(response.headers.get("Retry-After", "60"))
            except ValueError:
                retry_after = 60
            raise SocialRateLimitError("Instagram rate limit reached", retry_after)
        if response.status_code in {401, 403} or code in AUTH_ERROR_CODES or auth_error:
            raise SocialAuthError(f"Instagram authorization failed ({response.status_code}): {message}")
        if response.status_code >= 500:
            if ambiguous_on_timeout:
                raise SocialAmbiguousError(
                    f"Instagram returned {response.status_code}; publish state is unknown",
                    request_id=request_id,
                )
            raise SocialTransientError(f"Instagram returned {response.status_code}: {message}")
        raise SocialIntegrationError(f"Instagram rejected the request ({response.status_code}, code {code}): {message}")

    async def exchange_code(self, *, code: str, code_verifier: str) -> OAuthTokens:
        _ = code_verifier
        try:
            response = await self._request(
                "POST",
                TOKEN_URL,
                auth_error=True,
                data={
                    "client_id": settings.instagram_app_id,
                    "client_secret": settings.instagram_app_secret,
                    "grant_type": "authorization_code",
                    "redirect_uri": settings.instagram_redirect_uri,
                    "code": code,
                },
            )
            payload = response.json()
            item = payload[0] if isinstance(payload, list) else payload
            if isinstance(item, dict) and isinstance(item.get("data"), list):
                item = item["data"][0] if item["data"] else {}
            access_token = (item or {}).get("access_token")
            if not access_token:
                raise SocialAuthError("Instagram token response did not include an access token")
            permissions = (item or {}).get("permissions") or ""
            if isinstance(permissions, list):
                permissions = ",".join(str(permission) for permission in permissions)

            long_lived = await self._request(
                "GET",
                LONG_LIVED_TOKEN_URL,
                auth_error=True,
                params={
                    "grant_type": "ig_exchange_token",
                    "client_secret": settings.instagram_app_secret,
                    "access_token": access_token,
                },
            )
            long_data = long_lived.json()
        except SocialIntegrationError as exc:
            raise SocialAuthError(f"Instagram token exchange failed: {exc}") from exc

        token = long_data.get("access_token")
        if not token:
            raise SocialAuthError("Instagram did not return a long-lived access token")
        return OAuthTokens(
            access_token=token,
            # Instagram refreshes the long-lived access token with itself.
            refresh_token=token,
            expires_in=long_data.get("expires_in"),
            scope=permissions or None,
            token_type=long_data.get("token_type", "Bearer"),
        )

    async def refresh_access_token(self, refresh_token: str) -> OAuthTokens:
        try:
            response = await self._request(
                "GET",
                REFRESH_TOKEN_URL,
                auth_error=True,
                params={"grant_type": "ig_refresh_token", "access_token": refresh_token},
            )
            data = response.json()
        except SocialIntegrationError as exc:
            raise SocialAuthError(f"Instagram token refresh failed: {exc}") from exc
        token = data.get("access_token")
        if not token:
            raise SocialAuthError("Instagram did not return a refreshed access token")
        return OAuthTokens(
            access_token=token,
            refresh_token=token,
            expires_in=data.get("expires_in"),
            token_type=data.get("token_type", "Bearer"),
        )

    async def fetch_profile(self, access_token: str) -> AccountProfile:
        response = await self._request(
            "GET",
            f"{self._api_base}/me",
            headers={"Authorization": f"Bearer {access_token}"},
            params={"fields": "user_id,id,username,name,account_type,profile_picture_url"},
        )
        data = response.json()
        external_id = data.get("user_id") or data.get("id")
        if not external_id:
            raise SocialAuthError("Instagram profile response did not include a user id")
        username = data.get("username")
        return AccountProfile(
            external_account_id=str(external_id),
            display_name=data.get("name") or username,
            avatar_url=data.get("profile_picture_url"),
            account_type=data.get("account_type"),
            meta={"username": username, "instagram_user_id": str(data.get("user_id") or external_id)},
        )

    async def publish_text(
        self, *, access_token: str, author_urn: str, text: str, idempotency_key: str
    ) -> PublishResult:
        _ = (access_token, author_urn, text, idempotency_key)
        raise SocialIntegrationError("Instagram does not support text-only posts; attach a JPEG image")

    async def publish_image(
        self,
        *,
        access_token: str,
        author_urn: str,
        text: str,
        image_bytes: bytes,
        idempotency_key: str,
    ) -> PublishResult:
        _ = (access_token, author_urn, text, image_bytes, idempotency_key)
        raise SocialIntegrationError("Instagram publishing requires a public image URL; use publish_image_url instead")

    async def _wait_for_container(
        self,
        *,
        container_id: str,
        headers: dict[str, str],
        attempts: int = 5,
        interval_seconds: float = 2.0,
    ) -> None:
        """Wait briefly for an image container to become publishable.

        Instagram can take a moment to ingest the image. Publishing before the
        container reports ``FINISHED`` returns a rejection, so poll a few times
        first. Nothing has been published at this stage, which makes a timeout
        safe to retry.
        """

        status_code: str | None = None
        for attempt in range(attempts):
            response = await self._request(
                "GET",
                f"{self._api_base}/{container_id}",
                headers=headers,
                params={"fields": "status_code"},
            )
            status_code = response.json().get("status_code")
            if status_code in CONTAINER_READY_CODES:
                return
            if status_code in CONTAINER_FAILED_CODES:
                raise SocialIntegrationError(
                    f"Instagram media container failed with status {status_code}; attach a valid JPEG and retry"
                )
            if attempt < attempts - 1:
                await asyncio.sleep(interval_seconds)
        raise SocialTransientError(f"Instagram media container is not ready yet (status {status_code or 'unknown'})")

    async def publish_image_url(
        self,
        *,
        access_token: str,
        author_urn: str,
        text: str,
        image_url: str,
        idempotency_key: str,
    ) -> PublishResult:
        headers = {"Authorization": f"Bearer {access_token}"}
        container_response = await self._request(
            "POST",
            f"{self._api_base}/{author_urn}/media",
            headers=headers,
            data={"image_url": image_url, "caption": text[: self.max_text_length]},
        )
        container_id = container_response.json().get("id")
        if not container_id:
            raise SocialAmbiguousError(
                "Instagram created no media container id", request_id=self._request_id(container_response)
            )
        await self._wait_for_container(container_id=str(container_id), headers=headers)

        publish_response = await self._request(
            "POST",
            f"{self._api_base}/{author_urn}/media_publish",
            ambiguous_on_timeout=True,
            headers=headers,
            data={"creation_id": container_id},
        )
        media_id = publish_response.json().get("id")
        if not media_id:
            raise SocialAmbiguousError(
                "Instagram accepted the publish request but returned no media id",
                request_id=self._request_id(publish_response),
            )

        permalink: str | None = None
        try:
            permalink_response = await self._request(
                "GET",
                f"{self._api_base}/{media_id}",
                headers=headers,
                params={"fields": "permalink,media_product_type"},
            )
            permalink_data = permalink_response.json()
            permalink = permalink_data.get("permalink")
        except SocialIntegrationError as exc:
            # Publishing already succeeded; a failed permalink lookup must not
            # turn a successful post into an ambiguous retry.
            logger.warning("instagram_permalink_lookup_failed", exc_info=exc)

        return PublishResult(
            external_post_id=str(media_id),
            post_url=permalink,
            request_id=self._request_id(publish_response),
            meta={
                "container_id": str(container_id),
                "media_id": str(media_id),
                "idempotency_key": idempotency_key,
            },
        )

    async def fetch_post_metrics(self, *, access_token: str, external_post_id: str) -> dict[str, Any]:
        return {
            "available": False,
            "reason": (
                "Instagram insights require the instagram_business_manage_insights scope, which is not requested."
            ),
            "unavailable_metrics": [
                "impressions",
                "reach",
                "likes",
                "comments",
                "shares",
                "saved",
                "engagement_rate",
            ],
        }


def instagram_status() -> dict:
    publisher = InstagramPublisher()
    return {
        "platform": "instagram",
        "configured": publisher.configured,
        "api_version": settings.instagram_api_version,
        "scopes": settings.instagram_scopes,
        "requires_public_media": True,
        "notes": None
        if publisher.configured
        else "Set INSTAGRAM_APP_ID and INSTAGRAM_APP_SECRET, and use public HTTPS storage for media.",
    }


__all__ = ["InstagramPublisher", "instagram_status"]
