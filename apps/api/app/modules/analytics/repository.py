from __future__ import annotations

import uuid
from datetime import datetime

from app.modules.analytics.models import AnalyticsSnapshot, EngagementMetric, PostAnalytics, TrendPerformance
from app.modules.content.models import ContentPost
from app.modules.publishing.models import PublishedPost
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class AnalyticsRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def published_posts(
        self, workspace_id: uuid.UUID, start: datetime, end: datetime
    ) -> list[tuple[PublishedPost, ContentPost]]:
        rows = await self.db.execute(
            select(PublishedPost, ContentPost)
            .join(ContentPost, ContentPost.id == PublishedPost.content_post_id)
            .where(
                PublishedPost.workspace_id == workspace_id,
                PublishedPost.published_at >= start,
                PublishedPost.published_at <= end,
            )
            .order_by(PublishedPost.published_at.desc())
        )
        return [(row[0], row[1]) for row in rows.all()]

    async def latest_metrics(self, published_post_id: uuid.UUID) -> PostAnalytics | None:
        return (
            (
                await self.db.execute(
                    select(PostAnalytics)
                    .where(PostAnalytics.published_post_id == published_post_id)
                    .order_by(PostAnalytics.measured_at.desc())
                )
            )
            .scalars()
            .first()
        )

    async def metrics_for_post(self, published_post_id: uuid.UUID) -> list[PostAnalytics]:
        return list(
            (
                await self.db.execute(
                    select(PostAnalytics)
                    .where(PostAnalytics.published_post_id == published_post_id)
                    .order_by(PostAnalytics.measured_at.asc())
                )
            )
            .scalars()
            .all()
        )

    async def snapshots(self, workspace_id: uuid.UUID, start: datetime, end: datetime) -> list[AnalyticsSnapshot]:
        return list(
            (
                await self.db.execute(
                    select(AnalyticsSnapshot)
                    .where(
                        AnalyticsSnapshot.workspace_id == workspace_id,
                        AnalyticsSnapshot.snapshot_date >= start.date(),
                        AnalyticsSnapshot.snapshot_date <= end.date(),
                    )
                    .order_by(AnalyticsSnapshot.snapshot_date.asc())
                )
            )
            .scalars()
            .all()
        )

    async def latest_snapshot(self, workspace_id: uuid.UUID) -> AnalyticsSnapshot | None:
        return (
            (
                await self.db.execute(
                    select(AnalyticsSnapshot)
                    .where(AnalyticsSnapshot.workspace_id == workspace_id)
                    .order_by(AnalyticsSnapshot.snapshot_date.desc())
                )
            )
            .scalars()
            .first()
        )

    async def trend_performance(self, workspace_id: uuid.UUID) -> list[TrendPerformance]:
        return list(
            (
                await self.db.execute(
                    select(TrendPerformance)
                    .where(TrendPerformance.workspace_id == workspace_id)
                    .order_by(TrendPerformance.measured_at.desc())
                )
            )
            .scalars()
            .all()
        )

    async def metric_series(self, workspace_id: uuid.UUID, start: datetime, end: datetime) -> list[EngagementMetric]:
        return list(
            (
                await self.db.execute(
                    select(EngagementMetric)
                    .where(
                        EngagementMetric.workspace_id == workspace_id,
                        EngagementMetric.measured_at >= start,
                        EngagementMetric.measured_at <= end,
                    )
                    .order_by(EngagementMetric.measured_at.asc())
                )
            )
            .scalars()
            .all()
        )
