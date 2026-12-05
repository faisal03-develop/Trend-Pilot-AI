from __future__ import annotations

from datetime import datetime

from app.api.dependencies.workspace import WorkspaceContext, require_permission
from app.core.permissions import Permission
from app.modules.analytics.schemas import (
    AnalyticsOverview,
    AnalyticsSyncResponse,
    PostPerformanceItem,
    SnapshotRead,
    TrendPerformanceItem,
)
from app.modules.analytics.service import AnalyticsService
from fastapi import APIRouter, Depends, Query

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/overview", response_model=AnalyticsOverview)
async def overview(
    ctx: WorkspaceContext = Depends(require_permission(Permission.ANALYTICS_VIEW)),
    date_from: datetime | None = Query(default=None),
    date_to: datetime | None = Query(default=None),
) -> AnalyticsOverview:
    return await AnalyticsService(ctx.db).overview(ctx.workspace_id, date_from, date_to)


@router.get("/posts", response_model=list[PostPerformanceItem])
async def post_performance(
    ctx: WorkspaceContext = Depends(require_permission(Permission.ANALYTICS_VIEW)),
    date_from: datetime | None = Query(default=None),
    date_to: datetime | None = Query(default=None),
) -> list[PostPerformanceItem]:
    return await AnalyticsService(ctx.db).posts(ctx.workspace_id, date_from, date_to)


@router.get("/trends", response_model=list[TrendPerformanceItem])
async def trend_performance(
    ctx: WorkspaceContext = Depends(require_permission(Permission.ANALYTICS_VIEW)),
) -> list[TrendPerformanceItem]:
    return await AnalyticsService(ctx.db).trends(ctx.workspace_id)


@router.get("/snapshots", response_model=list[SnapshotRead])
async def snapshots(
    ctx: WorkspaceContext = Depends(require_permission(Permission.ANALYTICS_VIEW)),
    date_from: datetime | None = Query(default=None),
    date_to: datetime | None = Query(default=None),
) -> list[SnapshotRead]:
    return await AnalyticsService(ctx.db).snapshots(ctx.workspace_id, date_from, date_to)


@router.post("/sync", response_model=AnalyticsSyncResponse)
async def sync_analytics(
    ctx: WorkspaceContext = Depends(require_permission(Permission.ANALYTICS_VIEW)),
) -> AnalyticsSyncResponse:
    return await AnalyticsService(ctx.db).sync(ctx.workspace_id)
