from __future__ import annotations

from app.core.config import settings
from app.core.exceptions import IntegrationNotConfiguredError
from app.integrations.ai.base import AIProvider
from app.integrations.ai.gemini import GeminiProvider


def get_ai_provider(provider_name: str | None = None) -> AIProvider:
    name = (provider_name or settings.ai_provider).lower()
    if name == "gemini":
        return GeminiProvider()
    if name == "stub":
        if settings.is_production:
            raise IntegrationNotConfiguredError(
                "The stub AI provider is disabled in production", code="ai_stub_disabled"
            )
        from app.integrations.ai.stub import StubAIProvider

        return StubAIProvider()
    raise IntegrationNotConfiguredError(f"Unsupported AI provider: {name}", code="ai_provider_unsupported")


def ai_status() -> dict:
    configured = bool(settings.gemini_api_key) or settings.ai_provider == "stub"
    return {
        "provider": settings.ai_provider,
        "configured": configured,
        "text_model": settings.gemini_text_model,
        "image_model": settings.gemini_image_model,
        "notes": None
        if configured
        else "Set GEMINI_API_KEY to enable AI features. Set AI_PROVIDER=stub only for local development/tests.",
    }
