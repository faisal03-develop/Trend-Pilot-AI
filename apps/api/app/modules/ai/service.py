"""AI orchestration: quota checks, bounded retries, validation and usage logging."""

from __future__ import annotations

import time
import uuid
from typing import TypeVar

from app.core.config import settings
from app.core.exceptions import ExternalServiceError
from app.core.logging import get_logger
from app.integrations.ai.base import AIProvider
from app.modules.ai.models import AIGenerationJob, AIUsageLog
from app.modules.ai.provider import get_ai_provider
from app.modules.ai.repository import AIRepository
from pydantic import BaseModel, ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

logger = get_logger(__name__)
SchemaT = TypeVar("SchemaT", bound=BaseModel)

# Approximate USD per million tokens. Used for internal estimates only.
COST_TABLE = {
    "gemini-2.5-flash": (0.30, 2.50),
    "gemini-2.5-pro": (1.25, 10.00),
    "gemini-2.0-flash": (0.10, 0.40),
}


def estimate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    for prefix, (input_rate, output_rate) in COST_TABLE.items():
        if model.startswith(prefix):
            return round(
                (input_tokens / 1_000_000) * input_rate + (output_tokens / 1_000_000) * output_rate,
                6,
            )
    return 0.0


class AIService:
    def __init__(self, db: AsyncSession, provider: AIProvider | None = None) -> None:
        self.db = db
        self.provider = provider or get_ai_provider()
        self.repo = AIRepository(db)

    async def generate_structured(
        self,
        *,
        workspace_id: uuid.UUID,
        user_id: uuid.UUID | None,
        request_type: str,
        prompt: str,
        schema: type[SchemaT],
        system_instruction: str | None = None,
        model: str | None = None,
        temperature: float = 0.4,
        related_entity_type: str | None = None,
        related_entity_id: uuid.UUID | None = None,
        prompt_version: str | None = None,
    ) -> SchemaT:
        from app.modules.usage_limits.service import UsageLimitService

        await UsageLimitService(self.db).check_and_record(
            workspace_id=workspace_id,
            user_id=user_id,
            metric="ai_generations",
            source="ai_service",
            related_entity_type=related_entity_type,
            related_entity_id=related_entity_id,
            enforce=True,
        )
        job = AIGenerationJob(
            workspace_id=workspace_id,
            user_id=user_id,
            job_type=request_type,
            status="running",
            provider=self.provider.name,
            model=model or settings.gemini_text_model,
            input_payload={"prompt_preview": prompt[:500]},
            related_entity_type=related_entity_type,
            related_entity_id=related_entity_id,
            started_at=__import__("datetime").datetime.now(__import__("datetime").UTC),
            meta={"prompt_version": prompt_version},
        )
        self.db.add(job)
        await self.db.flush()
        attempt = 0
        last_error: Exception | None = None
        started = time.perf_counter()
        while attempt <= settings.ai_max_retries:
            attempt += 1
            try:
                result = await self.provider.generate_structured(
                    prompt=prompt,
                    schema=schema,
                    system_instruction=system_instruction,
                    model=model,
                    temperature=temperature,
                )
                validated = schema.model_validate(result.data)
                duration_ms = int((time.perf_counter() - started) * 1000)
                cost = estimate_cost(result.model, result.input_tokens, result.output_tokens)
                self.db.add(
                    AIUsageLog(
                        workspace_id=workspace_id,
                        user_id=user_id,
                        provider=self.provider.name,
                        model=result.model,
                        request_type=request_type,
                        prompt_version=prompt_version,
                        input_tokens=result.input_tokens,
                        output_tokens=result.output_tokens,
                        total_tokens=result.total_tokens,
                        estimated_cost=cost,
                        duration_ms=duration_ms,
                        status="success",
                        related_entity_type=related_entity_type,
                        related_entity_id=related_entity_id,
                        meta={"attempts": attempt},
                    )
                )
                job.status = "completed"
                job.output_payload = validated.model_dump()
                job.input_tokens = result.input_tokens
                job.output_tokens = result.output_tokens
                job.estimated_cost = cost
                job.finished_at = __import__("datetime").datetime.now(__import__("datetime").UTC)
                await self.db.commit()
                return validated
            except (ValidationError, ExternalServiceError) as exc:
                last_error = exc
                logger.warning(
                    "ai_attempt_failed",
                    extra={"event": "ai_attempt_failed", "attempt": attempt, "request_type": request_type},
                    exc_info=exc,
                )
                if isinstance(exc, ValidationError):
                    prompt = (
                        prompt + "\n\nYour previous response failed schema validation. "
                        "Return valid JSON matching the schema exactly."
                    )
        duration_ms = int((time.perf_counter() - started) * 1000)
        self.db.add(
            AIUsageLog(
                workspace_id=workspace_id,
                user_id=user_id,
                provider=self.provider.name,
                model=model or settings.gemini_text_model,
                request_type=request_type,
                prompt_version=prompt_version,
                duration_ms=duration_ms,
                status="failed",
                error_message=str(last_error)[:2000],
                related_entity_type=related_entity_type,
                related_entity_id=related_entity_id,
                meta={"attempts": attempt},
            )
        )
        job.status = "failed"
        job.error_message = str(last_error)[:2000]
        job.finished_at = __import__("datetime").datetime.now(__import__("datetime").UTC)
        await self.db.commit()
        if isinstance(last_error, ExternalServiceError):
            raise last_error
        raise ExternalServiceError(
            "The AI provider returned an invalid structured response after retries",
            code="ai_invalid_output",
        ) from last_error

    async def generate_image(
        self,
        *,
        workspace_id: uuid.UUID,
        user_id: uuid.UUID | None,
        prompt: str,
        model: str | None = None,
        related_entity_type: str | None = None,
        related_entity_id: uuid.UUID | None = None,
    ) -> tuple[bytes, str]:
        from app.modules.usage_limits.service import UsageLimitService

        await UsageLimitService(self.db).check_and_record(
            workspace_id=workspace_id,
            user_id=user_id,
            metric="ai_generations",
            source="ai_service_image",
            related_entity_type=related_entity_type,
            related_entity_id=related_entity_id,
            enforce=True,
        )
        started = time.perf_counter()
        try:
            data, mime = await self.provider.generate_image(prompt=prompt, model=model)
        except Exception as exc:
            logger.error("ai_image_generation_failed", extra={"event": "ai_image_generation_failed"}, exc_info=exc)
            raise
        self.db.add(
            AIUsageLog(
                workspace_id=workspace_id,
                user_id=user_id,
                provider=self.provider.name,
                model=model or settings.gemini_image_model,
                request_type="image_generation",
                duration_ms=int((time.perf_counter() - started) * 1000),
                status="success",
                related_entity_type=related_entity_type,
                related_entity_id=related_entity_id,
            )
        )
        await self.db.commit()
        return data, mime

    async def usage_summary(self, workspace_id: uuid.UUID, since=None) -> dict:
        return await self.repo.usage_summary(workspace_id, since)
