from __future__ import annotations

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
from app.integrations.social.instagram import InstagramPublisher, instagram_status
from app.integrations.social.linkedin import LinkedInPublisher, linkedin_status


def get_publisher(platform: str) -> SocialPublisher:
    normalized = platform.lower()
    if normalized == "linkedin":
        return LinkedInPublisher()
    if normalized == "instagram":
        return InstagramPublisher()
    raise SocialIntegrationError(f"Unsupported platform: {platform}")


def platform_statuses() -> list[dict]:
    return [linkedin_status(), instagram_status()]


__all__ = [
    "AccountProfile",
    "InstagramPublisher",
    "LinkedInPublisher",
    "OAuthTokens",
    "PublishResult",
    "SocialAmbiguousError",
    "SocialAuthError",
    "SocialIntegrationError",
    "SocialPublisher",
    "SocialRateLimitError",
    "SocialTransientError",
    "get_publisher",
    "instagram_status",
    "linkedin_status",
    "platform_statuses",
]
