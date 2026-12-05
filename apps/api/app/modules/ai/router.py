from __future__ import annotations

from app.api.dependencies.auth import CurrentUser
from app.api.dependencies.workspace import WorkspaceContext, require_permission
from app.core.permissions import Permission
from app.modules.ai.provider import ai_status
from app.modules.ai.repository import AIRepository
from app.modules.ai.schemas import AIGenerationJobRead, AIStatus, AIUsageRead, AIUsageSummary
from fastapi import APIRouter, Depends, Query

router = APIRouter(prefix="/ai", tags=["AI"])


@router.get("/status", response_model=AIStatus)
async def status(_: CurrentUser) -> AIStatus:
    return AIStatus.model_validate(ai_status())


@router.get("/usage", response_model=AIUsageSummary)
async def usage_summary(
    ctx: WorkspaceContext = Depends(require_permission(Permission.BILLING_VIEW)),
) -> AIUsageSummary:
    data = await AIRepository(ctx.db).usage_summary(ctx.workspace_id)
    return AIUsageSummary.model_validate(data)


@router.get("/usage/events", response_model=list[AIUsageRead])
async def usage_events(
    ctx: WorkspaceContext = Depends(require_permission(Permission.BILLING_VIEW)),
    limit: int = Query(default=100, ge=1, le=500),
) -> list[AIUsageRead]:
    return [AIUsageRead.model_validate(item) for item in await AIRepository(ctx.db).list_usage(ctx.workspace_id, limit)]


@router.get("/jobs", response_model=list[AIGenerationJobRead])
async def list_jobs(
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_VIEW)),
    limit: int = Query(default=50, ge=1, le=200),
) -> list[AIGenerationJobRead]:
    return [
        AIGenerationJobRead.model_validate(item)
        for item in await AIRepository(ctx.db).list_jobs(ctx.workspace_id, limit)
    ]


@router.get("/jobs/{job_id}", response_model=AIGenerationJobRead)
async def get_job(
    job_id: str,
    ctx: WorkspaceContext = Depends(require_permission(Permission.CONTENT_VIEW)),
) -> AIGenerationJobRead:
    import uuid as _uuid

    from app.core.exceptions import NotFoundError

    job = await AIRepository(ctx.db).get_job(ctx.workspace_id, _uuid.UUID(job_id))
    if job is None:
        raise NotFoundError("AI job not found", code="ai_job_not_found")
    return AIGenerationJobRead.model_validate(job)
