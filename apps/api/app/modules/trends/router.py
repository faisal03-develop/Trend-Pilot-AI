from __future__ import annotations

import uuid
from datetime import datetime

from app.api.dependencies.pagination import PaginationDep
from app.api.dependencies.workspace import WorkspaceContext, get_workspace_context, require_permission
from app.core.logging import get_logger
from app.core.permissions import Permission
from app.modules.trends.schemas import (
    AnalyzeResponse,
    ObservationRead,
    RefreshResponse,
    ScoreBreakdown,
    TrendCategoryCreate,
    TrendCategoryRead,
    TrendFilters,
    TrendRead,
    TrendSourceRead,
    WatchlistCreate,
    WatchlistRead,
)
from app.modules.trends.service import TrendService
from app.shared.enums.status import TrendLifecycle
from app.shared.schemas.common import MessageResponse, Page
from fastapi import APIRouter, Depends, Query, status

router = APIRouter(prefix="/trends", tags=["Trends"])
logger = get_logger(__name__)


def trend_filters(
    lifecycle: TrendLifecycle | None = Query(default=None),
    category_id: uuid.UUID | None = Query(default=None),
    min_score: float | None = Query(default=None, ge=0, le=100),
    max_score: float | None = Query(default=None, ge=0, le=100),
    search: str | None = Query(default=None, max_length=200),
    watchlisted: bool | None = Query(default=None),
    date_from: datetime | None = Query(default=None),
    date_to: datetime | None = Query(default=None),
    sort_by: str = Query(default="score", pattern="^(score|momentum|last_seen_at|first_seen_at|title|created_at)$"),
) -> TrendFilters:
    return TrendFilters(
        lifecycle=lifecycle,
        category_id=category_id,
        min_score=min_score,
        max_score=max_score,
        search=search,
        watchlisted=watchlisted,
        date_from=date_from,
        date_to=date_to,
        sort_by=sort_by,
    )


@router.get("", response_model=Page[TrendRead])
async def list_trends(
    ctx: WorkspaceContext = Depends(require_permission(Permission.TREND_VIEW)),
    pagination: PaginationDep = None,  # type: ignore[assignment]
    filters: TrendFilters = Depends(trend_filters),
) -> Page[TrendRead]:
    items, total = await TrendService(ctx.db).list_items(
        ctx.workspace_id, filters, ctx.user.id, page=pagination.page, page_size=pagination.page_size
    )
    return Page.build(items, total, pagination.page, pagination.page_size)


@router.get("/watchlist", response_model=list[TrendRead])
async def list_watchlist(
    ctx: WorkspaceContext = Depends(require_permission(Permission.TREND_VIEW)),
) -> list[TrendRead]:
    return await TrendService(ctx.db).list_watchlist(ctx.workspace_id, ctx.user.id)


@router.get("/categories", response_model=list[TrendCategoryRead])
async def list_categories(
    ctx: WorkspaceContext = Depends(require_permission(Permission.TREND_VIEW)),
) -> list[TrendCategoryRead]:
    return await TrendService(ctx.db).list_categories(ctx.workspace_id)


@router.post("/categories", response_model=TrendCategoryRead, status_code=status.HTTP_201_CREATED)
async def create_category(
    payload: TrendCategoryCreate,
    ctx: WorkspaceContext = Depends(require_permission(Permission.TREND_MANAGE)),
) -> TrendCategoryRead:
    return TrendCategoryRead.model_validate(await TrendService(ctx.db).create_category(ctx.workspace_id, payload))


@router.post("/refresh", response_model=RefreshResponse, status_code=status.HTTP_202_ACCEPTED)
async def refresh_trends(
    ctx: WorkspaceContext = Depends(require_permission(Permission.TREND_MANAGE)),
    sync: bool = Query(default=False, description="Run consolidation inline (development/testing)"),
) -> RefreshResponse:
    if not sync:
        try:
            from app.workers.tasks.trend_analysis import analyze_workspace_task

            analyze_workspace_task.delay(str(ctx.workspace_id))
            return RefreshResponse(
                trends_created=0,
                trends_updated=0,
                items_processed=0,
                message="Trend consolidation queued",
            )
        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "trend_refresh_enqueue_failed",
                extra={"event": "trend_refresh_enqueue_failed", "error": str(exc)},
            )
    stats = await TrendService(ctx.db).consolidate(ctx.workspace_id)
    return RefreshResponse(**stats, message="Trend consolidation completed")


@router.get("/{trend_id}", response_model=TrendRead)
async def get_trend(
    trend_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.TREND_VIEW)),
) -> TrendRead:
    return await TrendService(ctx.db).get(ctx.workspace_id, trend_id, ctx.user.id)


@router.get("/{trend_id}/sources", response_model=list[TrendSourceRead])
async def trend_sources(
    trend_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.TREND_VIEW)),
) -> list[TrendSourceRead]:
    return await TrendService(ctx.db).sources(ctx.workspace_id, trend_id)


@router.get("/{trend_id}/history", response_model=list[ObservationRead])
async def trend_history(
    trend_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.TREND_VIEW)),
    limit: int = Query(default=200, ge=1, le=1000),
) -> list[ObservationRead]:
    return await TrendService(ctx.db).history(ctx.workspace_id, trend_id, limit)


@router.get("/{trend_id}/breakdown", response_model=ScoreBreakdown)
async def trend_breakdown(
    trend_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.TREND_VIEW)),
) -> ScoreBreakdown:
    return await TrendService(ctx.db).breakdown(ctx.workspace_id, trend_id)


@router.post("/{trend_id}/analyze", response_model=AnalyzeResponse)
async def analyze_trend(
    trend_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.TREND_MANAGE)),
) -> AnalyzeResponse:
    trend = await TrendService(ctx.db).analyze(ctx.workspace_id, trend_id)
    return AnalyzeResponse(
        trend_id=trend.id,
        score=trend.score,
        lifecycle=trend.lifecycle,
        score_breakdown=trend.score_breakdown,
        message="Trend re-scored",
    )


@router.post("/{trend_id}/watchlist", response_model=WatchlistRead, status_code=201)
async def add_watchlist(
    trend_id: uuid.UUID,
    payload: WatchlistCreate,
    ctx: WorkspaceContext = Depends(get_workspace_context),
) -> WatchlistRead:
    entry = await TrendService(ctx.db).add_watchlist(ctx.workspace_id, trend_id, ctx.user.id, payload.notes)
    return WatchlistRead.model_validate(entry)


@router.delete("/{trend_id}/watchlist", response_model=MessageResponse)
async def remove_watchlist(
    trend_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(get_workspace_context),
) -> MessageResponse:
    await TrendService(ctx.db).remove_watchlist(ctx.workspace_id, trend_id, ctx.user.id)
    return MessageResponse(message="Removed from watchlist")
