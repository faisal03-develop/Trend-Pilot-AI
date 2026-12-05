"""Google Gemini provider using the official google-genai SDK."""

from __future__ import annotations

import json
import time
from typing import Any

from pydantic import BaseModel, ValidationError

from app.core.config import settings
from app.core.exceptions import ExternalServiceError, IntegrationNotConfiguredError
from app.core.logging import get_logger
from app.integrations.ai.base import AIProvider, AIProviderResult

logger = get_logger(__name__)


class GeminiProvider(AIProvider):
    name = "gemini"

    def __init__(self, api_key: str | None = None, timeout: float | None = None) -> None:
        self.api_key = api_key or settings.gemini_api_key
        self.timeout = timeout or settings.ai_request_timeout_seconds
        if not self.api_key:
            raise IntegrationNotConfiguredError(
                "GEMINI_API_KEY is not configured. AI generation is unavailable.",
                code="ai_not_configured",
            )
        self._client: Any | None = None

    def _get_client(self):
        if self._client is None:
            try:
                from google import genai
            except ImportError as exc:  # pragma: no cover - dependency guard
                raise IntegrationNotConfiguredError("google-genai is not installed") from exc
            self._client = genai.Client(api_key=self.api_key)
        return self._client

    async def generate_structured(
        self,
        *,
        prompt: str,
        schema: type[BaseModel],
        system_instruction: str | None = None,
        model: str | None = None,
        temperature: float = 0.4,
    ) -> AIProviderResult:
        from google.genai import types

        client = self._get_client()
        model_name = model or settings.gemini_text_model
        started = time.perf_counter()
        try:
            response = await client.aio.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=temperature,
                    response_mime_type="application/json",
                    response_schema=schema,
                ),
            )
        except ValidationError:
            raise
        except Exception as exc:  # noqa: BLE001
            logger.error("gemini_request_failed", extra={"event": "gemini_request_failed"}, exc_info=exc)
            raise ExternalServiceError("Gemini request failed", code="ai_request_failed") from exc
        duration_ms = int((time.perf_counter() - started) * 1000)
        text = getattr(response, "text", None)
        data = getattr(response, "parsed", None)
        if isinstance(data, BaseModel):
            data = data.model_dump()
        if not isinstance(data, dict):
            if not text:
                raise ExternalServiceError("Gemini returned an empty response", code="ai_empty_response")
            try:
                data = json.loads(text)
            except json.JSONDecodeError as exc:
                raise ExternalServiceError("Gemini returned malformed JSON", code="ai_malformed_response") from exc
        usage = getattr(response, "usage_metadata", None)
        return AIProviderResult(
            data=data,
            model=model_name,
            input_tokens=int(getattr(usage, "prompt_token_count", 0) or 0) if usage else 0,
            output_tokens=int(getattr(usage, "candidates_token_count", 0) or 0) if usage else 0,
            duration_ms=duration_ms,
            raw_text=text,
        )

    async def generate_text(
        self,
        *,
        prompt: str,
        system_instruction: str | None = None,
        model: str | None = None,
        temperature: float = 0.4,
    ) -> AIProviderResult:
        from google.genai import types

        client = self._get_client()
        model_name = model or settings.gemini_text_model
        started = time.perf_counter()
        try:
            response = await client.aio.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(system_instruction=system_instruction, temperature=temperature),
            )
        except Exception as exc:  # noqa: BLE001
            logger.error("gemini_text_request_failed", extra={"event": "gemini_text_request_failed"}, exc_info=exc)
            raise ExternalServiceError("Gemini request failed", code="ai_request_failed") from exc
        usage = getattr(response, "usage_metadata", None)
        return AIProviderResult(
            data={"text": response.text},
            model=model_name,
            input_tokens=int(getattr(usage, "prompt_token_count", 0) or 0) if usage else 0,
            output_tokens=int(getattr(usage, "candidates_token_count", 0) or 0) if usage else 0,
            duration_ms=int((time.perf_counter() - started) * 1000),
            raw_text=response.text,
        )

    async def generate_image(self, *, prompt: str, model: str | None = None) -> tuple[bytes, str]:
        from google.genai import types

        client = self._get_client()
        model_name = model or settings.gemini_image_model
        try:
            response = await client.aio.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(response_modalities=["IMAGE"]),
            )
        except Exception as exc:  # noqa: BLE001
            logger.error("gemini_image_failed", extra={"event": "gemini_image_failed"}, exc_info=exc)
            raise ExternalServiceError("Gemini image generation failed", code="image_generation_failed") from exc
        candidates = getattr(response, "candidates", None) or []
        for candidate in candidates:
            content = getattr(candidate, "content", None)
            for part in getattr(content, "parts", None) or []:
                inline = getattr(part, "inline_data", None)
                if inline and getattr(inline, "data", None):
                    mime = getattr(inline, "mime_type", "image/png") or "image/png"
                    data = inline.data
                    if isinstance(data, str):
                        import base64

                        data = base64.b64decode(data)
                    return bytes(data), mime
        raise ExternalServiceError("Gemini did not return an image", code="image_generation_empty")
