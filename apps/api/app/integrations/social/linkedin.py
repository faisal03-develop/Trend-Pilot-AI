"""LinkedIn OAuth 2.0 + Posts API adapter.

Docs: https://learn.microsoft.com/en-us/linkedin/
Publishing uses the versioned REST Posts API. Every publish request carries an
idempotency key. Timeouts and 5xx responses are treated as *ambiguous*: the
post may have been created, so we never blindly retry.
"""

from __future__ import annotations

import hashlib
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

AUTHORIZE_URL = "https://www.linkedin.com/oauth/v2/authorization"
TOKEN_URL = "https://www.linkedin.com/oauth/v2/accessToken"
USERINFO_URL = "https://api.linkedin.com/v2/userinfo"
POSTS_URL = "https://api.linkedin.com/rest/posts"
IMAGES_INIT_URL = "https://api.linkedin.com/rest/images?action=initializeUpload"


class LinkedInPublisher(SocialPublisher):
    platform = "linkedin"

    def __init__(self, client: httpx.AsyncClient | None = None, timeout: float = 30.0) -> None:
        self._client = client
        self.timeout = timeout

    @property
    def configured(self) -> bool:
        return bool(settings.linkedin_client_id and settings.linkedin_client_secret)

    def _headers(self, access_token: str) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {access_token}",
            "X-Restli-Protocol-Version": "2.0.0",
            "LinkedIn-Version": settings.linkedin_api_version,
            "Content-Type": "application/json",
        }

    def authorization_url(self, *, state: str, code_challenge: str) -> str:
        # LinkedIn's standard 3-legged OAuth flow does not implement PKCE. It
        # ignores code_challenge on authorize but rejects code_verifier during
        # the token exchange, so PKCE must be omitted entirely. The signed,
        # expiring state JWT still provides CSRF protection.
        _ = code_challenge
        if not settings.linkedin_client_id:
            raise SocialIntegrationError("LINKEDIN_CLIENT_ID is not configured")
        params = {
            "response_type": "code",
            "client_id": settings.linkedin_client_id,
            "redirect_uri": settings.linkedin_redirect_uri,
            "state": state,
            "scope": " ".join(settings.linkedin_scopes),
        }
        return f"{AUTHORIZE_URL}?{urlencode(params)}"

    async def _request(self, method: str, url: str, **kwargs: Any) -> httpx.Response:
        owned = self._client is None
        client = self._client or httpx.AsyncClient(timeout=self.timeout)
        try:
            response = await client.request(method, url, **kwargs)
        except httpx.TimeoutException as exc:
            raise SocialAmbiguousError("LinkedIn request timed out; the result is unknown", request_id=None) from exc
        except httpx.HTTPError as exc:
            raise SocialTransientError(f"LinkedIn request failed: {exc}") from exc
        finally:
            if owned:
                await client.aclose()
        if response.status_code == 429:
            retry_after = int(response.headers.get("Retry-After", "60"))
            raise SocialRateLimitError("LinkedIn rate limit reached", retry_after)
        if response.status_code in {401, 403}:
            logger.warning(
                "linkedin_auth_rejected",
                extra={
                    "url": url,
                    "status_code": response.status_code,
                    "response_body": response.text[:500],
                },
            )
            raise SocialAuthError(f"LinkedIn authorization failed ({response.status_code}): {response.text[:300]}")
        if response.status_code >= 500:
            raise SocialAmbiguousError(
                f"LinkedIn returned {response.status_code}; publish state is unknown",
                request_id=response.headers.get("x-li-request-id") or response.headers.get("X-LI-Request-Id"),
            )
        if response.status_code >= 400:
            raise SocialIntegrationError(
                f"LinkedIn rejected the request ({response.status_code}): {response.text[:500]}"
            )
        return response

    async def exchange_code(self, *, code: str, code_verifier: str) -> OAuthTokens:
        # LinkedIn rejects token exchanges that include a code_verifier (PKCE),
        # even one that matches the code_challenge from the authorize request.
        _ = code_verifier
        response = await self._request(
            "POST",
            TOKEN_URL,
            data={
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": settings.linkedin_redirect_uri,
                "client_id": settings.linkedin_client_id,
                "client_secret": settings.linkedin_client_secret,
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        data = response.json()
        if not data.get("access_token"):
            raise SocialAuthError("LinkedIn token response did not include an access token")
        return OAuthTokens(
            access_token=data["access_token"],
            refresh_token=data.get("refresh_token"),
            expires_in=data.get("expires_in"),
            scope=data.get("scope"),
            token_type=data.get("token_type", "Bearer"),
        )

    async def refresh_access_token(self, refresh_token: str) -> OAuthTokens:
        response = await self._request(
            "POST",
            TOKEN_URL,
            data={
                "grant_type": "refresh_token",
                "refresh_token": refresh_token,
                "client_id": settings.linkedin_client_id,
                "client_secret": settings.linkedin_client_secret,
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        data = response.json()
        return OAuthTokens(
            access_token=data["access_token"],
            refresh_token=data.get("refresh_token", refresh_token),
            expires_in=data.get("expires_in"),
            scope=data.get("scope"),
        )

    async def fetch_profile(self, access_token: str) -> AccountProfile:
        response = await self._request("GET", USERINFO_URL, headers={"Authorization": f"Bearer {access_token}"})
        data = response.json()
        subject = data.get("sub")
        if not subject:
            raise SocialAuthError("LinkedIn userinfo response did not include a subject")
        return AccountProfile(
            external_account_id=str(subject),
            display_name=data.get("name"),
            avatar_url=data.get("picture"),
            account_type="person",
            email=data.get("email"),
            meta={"given_name": data.get("given_name"), "family_name": data.get("family_name")},
        )

    async def publish_text(
        self, *, access_token: str, author_urn: str, text: str, idempotency_key: str
    ) -> PublishResult:
        payload = {
            "author": author_urn,
            "commentary": text,
            "visibility": "PUBLIC",
            "distribution": {
                "feedDistribution": "MAIN_FEED",
                "targetEntities": [],
                "thirdPartyDistributionChannels": [],
            },
            "lifecycleState": "PUBLISHED",
            "isReshareDisabledByAuthor": False,
        }
        return await self._publish(access_token, payload, idempotency_key)

    async def publish_image(
        self,
        *,
        access_token: str,
        author_urn: str,
        text: str,
        image_bytes: bytes,
        idempotency_key: str,
    ) -> PublishResult:
        owned = self._client is None
        client = self._client or httpx.AsyncClient(timeout=self.timeout)
        try:
            init = await client.post(
                IMAGES_INIT_URL,
                headers=self._headers(access_token),
                json={"initializeUploadRequest": {"owner": author_urn}},
            )
            if init.status_code >= 400:
                raise SocialIntegrationError(
                    f"LinkedIn image upload initialization failed ({init.status_code}): {init.text[:300]}"
                )
            upload_url = (init.json().get("value") or {}).get("uploadUrl")
            image_urn = (init.json().get("value") or {}).get("image")
            if not upload_url or not image_urn:
                raise SocialIntegrationError("LinkedIn did not return an upload URL")
            upload = await client.put(
                upload_url,
                content=image_bytes,
                headers={"Authorization": f"Bearer {access_token}", "Content-Type": "application/octet-stream"},
            )
            if upload.status_code >= 400:
                raise SocialIntegrationError(f"LinkedIn image upload failed ({upload.status_code})")
            payload = {
                "author": author_urn,
                "commentary": text,
                "visibility": "PUBLIC",
                "distribution": {"feedDistribution": "MAIN_FEED"},
                "content": {"media": {"id": image_urn}},
                "lifecycleState": "PUBLISHED",
            }
            return await self._publish(access_token, payload, idempotency_key)
        except httpx.TimeoutException as exc:
            raise SocialAmbiguousError("LinkedIn image upload timed out; the result is unknown") from exc
        except httpx.HTTPError as exc:
            raise SocialTransientError(f"LinkedIn image upload failed: {exc}") from exc
        finally:
            if owned:
                await client.aclose()

    async def _publish(self, access_token: str, payload: dict[str, Any], idempotency_key: str) -> PublishResult:
        headers = {
            **self._headers(access_token),
            "X-Restli-Idempotency-Key": hashlib.sha256(idempotency_key.encode()).hexdigest()[:64],
        }
        owned = self._client is None
        client = self._client or httpx.AsyncClient(timeout=self.timeout)
        try:
            response = await client.post(POSTS_URL, headers=headers, json=payload)
        except httpx.TimeoutException as exc:
            raise SocialAmbiguousError("LinkedIn publish timed out; verify the post before retrying") from exc
        except httpx.HTTPError as exc:
            raise SocialTransientError(f"LinkedIn publish failed before a response: {exc}") from exc
        finally:
            if owned:
                await client.aclose()
        request_id = response.headers.get("x-restli-id") or response.headers.get("x-li-request-id")
        if response.status_code == 429:
            raise SocialRateLimitError("LinkedIn publish rate limit reached")
        if response.status_code in {401, 403}:
            raise SocialAuthError("LinkedIn access token is invalid or lacks w_member_social")
        if response.status_code >= 500:
            raise SocialAmbiguousError(
                f"LinkedIn returned {response.status_code}; verify before retrying", request_id=request_id
            )
        if response.status_code >= 400:
            raise SocialIntegrationError(f"LinkedIn rejected the post ({response.status_code}): {response.text[:500]}")
        # 201 documents the created post via the Rest.li ID header.
        external_id = response.headers.get("x-restli-id") or request_id
        if not external_id:
            raise SocialAmbiguousError("LinkedIn accepted the request but returned no post id", request_id=request_id)
        return PublishResult(
            external_post_id=external_id,
            post_url=f"https://www.linkedin.com/feed/update/{external_id}/"
            if external_id.startswith("urn:li:share")
            else None,
            request_id=request_id,
            meta={"status_code": response.status_code},
        )

    async def fetch_post_metrics(self, *, access_token: str, external_post_id: str) -> dict[str, Any]:
        """Fetch metrics only from documented endpoints.

        LinkedIn's organizational social actions API requires additional
        permissions and only exposes some metrics. We return an explicit
        unavailable marker rather than estimating numbers.
        """
        return {
            "available": False,
            "reason": "Post-level LinkedIn metrics require additional API permissions that are not configured.",
            "unavailable_metrics": ["impressions", "reactions", "comments", "reposts", "clicks", "engagement_rate"],
        }


def linkedin_status() -> dict:
    publisher = LinkedInPublisher()
    return {
        "platform": "linkedin",
        "configured": publisher.configured,
        "api_version": settings.linkedin_api_version,
        "scopes": settings.linkedin_scopes,
        "notes": None if publisher.configured else "Set LINKEDIN_CLIENT_ID and LINKEDIN_CLIENT_SECRET to enable OAuth.",
    }
