from __future__ import annotations

from app.api.dependencies.workspace import WorkspaceContext, require_permission
from app.core.permissions import Permission
from app.modules.categories.service import CategoryService
from app.modules.trends.schemas import TrendCategoryCreate, TrendCategoryRead
from fastapi import APIRouter, Depends, status

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("", response_model=list[TrendCategoryRead])
async def list_categories(
    ctx: WorkspaceContext = Depends(require_permission(Permission.TREND_VIEW)),
) -> list[TrendCategoryRead]:
    return [
        TrendCategoryRead.model_validate(item) for item in await CategoryService(ctx.db).list_items(ctx.workspace_id)
    ]


@router.post("", response_model=TrendCategoryRead, status_code=status.HTTP_201_CREATED)
async def create_category(
    payload: TrendCategoryCreate,
    ctx: WorkspaceContext = Depends(require_permission(Permission.TREND_MANAGE)),
) -> TrendCategoryRead:
    return TrendCategoryRead.model_validate(await CategoryService(ctx.db).create(ctx.workspace_id, payload))
