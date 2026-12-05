from __future__ import annotations

from app.api.dependencies.workspace import WorkspaceContext, require_permission
from app.core.permissions import Permission
from app.modules.categories.service import CategoryService
from app.modules.trends.schemas import TrendCategoryRead
from fastapi import APIRouter, Depends

router = APIRouter(prefix="/topics", tags=["Topics"])


@router.get("", response_model=list[TrendCategoryRead])
async def list_topics(
    ctx: WorkspaceContext = Depends(require_permission(Permission.TREND_VIEW)),
) -> list[TrendCategoryRead]:
    return [
        TrendCategoryRead.model_validate(item) for item in await CategoryService(ctx.db).list_items(ctx.workspace_id)
    ]
