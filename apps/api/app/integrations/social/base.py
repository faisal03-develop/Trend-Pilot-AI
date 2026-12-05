"""Social platform publishing contract."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


class SocialIntegrationError(Exception):
    retryable = False
    error_type = "social_error"
    ambiguous = False


class SocialAuthError(SocialIntegrationError):
    error_type = "auth_error"


class SocialRateLimitError(SocialIntegrationError):
    retryable = True
    error_type = "rate_limited"

    def __init__(self, message: str, retry_after_seconds: int = 60) -> None:
        super().__init__(message)
        self.retry_after_seconds = retry_after_seconds


class SocialTransientError(SocialIntegrationError):
    retryable = True
    error_type = "transient_error"


class SocialAmbiguousError(SocialIntegrationError):
    """The platform may or may not have accepted the post. Never blind-retry."""

    retryable = False
    ambiguous = True
    error_type = "ambiguous_publish_result"

    def __init__(self, message: str, request_id: str | None = None) -> None:
        super().__init__(message)
        self.request_id = request_id


@dataclass(slots=True)
class OAuthTokens:
    access_token: str
    refresh_token: str | None = None
    expires_in: int | None = None
    scope: str | None = None
    token_type: str = "Bearer"
    id_token: str | None = None


@dataclass(slots=True)
class AccountProfile:
    external_account_id: str
    display_name: str | None
    avatar_url: str | None = None
    account_type: str | None = None
    email: str | None = None
    meta: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class PublishResult:
    external_post_id: str
    post_url: str | None = None
    request_id: str | None = None
    meta: dict[str, Any] = field(default_factory=dict)


class SocialPublisher(ABC):
    platform: str
    requires_image: bool = False
    requires_public_media_url: bool = False
    max_text_length: int | None = None

    @property
    def configured(self) -> bool:
        return True

    @abstractmethod
    def authorization_url(self, *, state: str, code_challenge: str) -> str: ...

    @abstractmethod
    async def exchange_code(self, *, code: str, code_verifier: str) -> OAuthTokens: ...

    @abstractmethod
    async def refresh_access_token(self, refresh_token: str) -> OAuthTokens: ...

    @abstractmethod
    async def fetch_profile(self, access_token: str) -> AccountProfile: ...

    @abstractmethod
    async def publish_text(
        self, *, access_token: str, author_urn: str, text: str, idempotency_key: str
    ) -> PublishResult: ...

    @abstractmethod
    async def publish_image(
        self,
        *,
        access_token: str,
        author_urn: str,
        text: str,
        image_bytes: bytes,
        idempotency_key: str,
    ) -> PublishResult: ...

    async def publish_image_url(
        self,
        *,
        access_token: str,
        author_urn: str,
        text: str,
        image_url: str,
        idempotency_key: str,
    ) -> PublishResult:
        raise NotImplementedError("This platform does not publish images from a URL")

    async def fetch_post_metrics(self, *, access_token: str, external_post_id: str) -> dict[str, Any]:
        raise NotImplementedError("This platform does not expose post metrics")
