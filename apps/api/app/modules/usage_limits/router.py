from __future__ import annotations

from app.api.dependencies.workspace import WorkspaceContext, require_permission
from app.core.permissions import Permission
from app.modules.billing.schemas import UsageRead
from app.modules.usage_limits.service import UsageLimitService
from fastapi import APIRouter, Depends

router = APIRouter(prefix="/usage", tags=["Usage"])


@router.get("", response_model=UsageRead)
async def get_usage(
    ctx: WorkspaceContext = Depends(require_permission(Permission.BILLING_VIEW)),
) -> UsageRead:
    return UsageRead.model_validate(await UsageLimitService(ctx.db).usage_overview(ctx.workspace_id))
