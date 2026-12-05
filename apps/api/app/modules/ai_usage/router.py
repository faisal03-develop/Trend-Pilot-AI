from __future__ import annotations

from app.api.dependencies.workspace import WorkspaceContext, require_permission
from app.core.permissions import Permission
from app.modules.ai.repository import AIRepository
from app.modules.ai.schemas import AIUsageRead, AIUsageSummary
from fastapi import APIRouter, Depends, Query

router = APIRouter(prefix="/ai-usage", tags=["AI Usage"])


@router.get("", response_model=AIUsageSummary)
async def summary(ctx: WorkspaceContext = Depends(require_permission(Permission.BILLING_VIEW))) -> AIUsageSummary:
    return AIUsageSummary.model_validate(await AIRepository(ctx.db).usage_summary(ctx.workspace_id))


@router.get("/events", response_model=list[AIUsageRead])
async def events(
    ctx: WorkspaceContext = Depends(require_permission(Permission.BILLING_VIEW)),
    limit: int = Query(default=100, ge=1, le=500),
) -> list[AIUsageRead]:
    return [AIUsageRead.model_validate(item) for item in await AIRepository(ctx.db).list_usage(ctx.workspace_id, limit)]
