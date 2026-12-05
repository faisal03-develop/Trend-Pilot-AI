from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from app.core.logging import get_logger
from app.integrations.social import SocialIntegrationError, get_publisher
from app.modules.analytics.aggregation import aggregate_metrics, period_bounds
from app.modules.analytics.models import AnalyticsSnapshot, EngagementMetric, PostAnalytics
from app.modules.analytics.repository import AnalyticsRepository
from app.modules.analytics.schemas import (
    AnalyticsOverview,
    AnalyticsSyncResponse,
    PostPerformanceItem,
    SnapshotRead,
    TrendPerformanceItem,
)
from app.modules.social_accounts.service import SocialAccountService
from sqlalchemy.ext.asyncio import AsyncSession

logger = get_logger(__name__)

ALL_METRICS = ["impressions", "reactions", "comments", "reposts", "clicks", "engagement_rate"]


class AnalyticsService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = AnalyticsRepository(db)

    async def overview(
        self, workspace_id: uuid.UUID, date_from: datetime | None = None, date_to: datetime | None = None
    ) -> AnalyticsOverview:
        start, end = period_bounds(date_from, date_to)
        posts = await self.repo.published_posts(workspace_id, start, end)
        rows: list[PostAnalytics] = []
        measured_at: datetime | None = None
        for published, _ in posts:
            metric = await self.repo.latest_metrics(published.id)
            if metric is not None:
                rows.append(metric)
                measured_at = max(measured_at, metric.measured_at) if measured_at else metric.measured_at
        aggregated = aggregate_metrics(rows)
        return AnalyticsOverview(
            period_start=start,
            period_end=end,
            published_posts=len(posts),
            measured_at=measured_at,
            **aggregated,
        )

    async def posts(
        self, workspace_id: uuid.UUID, date_from: datetime | None = None, date_to: datetime | None = None
    ) -> list[PostPerformanceItem]:
        start, end = period_bounds(date_from, date_to)
        rows = await self.repo.published_posts(workspace_id, start, end)
        items: list[PostPerformanceItem] = []
        for published, post in rows:
            metric = await self.repo.latest_metrics(published.id)
            metrics: dict[str, Any] = {}
            if metric is None:
                metrics = {**{name: None for name in ALL_METRICS}, "unavailable_metrics": ALL_METRICS}
            else:
                metrics = {
                    "impressions": metric.impressions,
                    "reactions": metric.reactions,
                    "comments": metric.comments,
                    "reposts": metric.reposts,
                    "clicks": metric.clicks,
                    "engagement_rate": metric.engagement_rate,
                    "unavailable_metrics": metric.unavailable_metrics,
                    "measured_at": metric.measured_at.isoformat(),
                }
            items.append(
                PostPerformanceItem(
                    published_post_id=published.id,
                    content_post_id=published.content_post_id,
                    title=post.title,
                    format=post.format,
                    published_at=published.published_at,
                    metrics=metrics,
                )
            )
        return items

    async def trends(self, workspace_id: uuid.UUID) -> list[TrendPerformanceItem]:
        items: list[TrendPerformanceItem] = []
        from app.modules.content.models import ContentPost
        from app.modules.publishing.models import PublishedPost
        from app.modules.trends.models import Trend
        from sqlalchemy import select

        rows = await self.db.execute(
            select(ContentPost.trend_id, Trend.title, ContentPost.id)
            .join(Trend, Trend.id == ContentPost.trend_id)
            .where(ContentPost.workspace_id == workspace_id, ContentPost.trend_id.is_not(None))
        )
        grouped: dict[uuid.UUID, dict[str, Any]] = {}
        for trend_id, title, content_id in rows.all():
            if trend_id is None:
                continue
            entry = grouped.setdefault(trend_id, {"title": title, "posts": 0, "metrics": {}})
            entry["posts"] += 1
            published = (
                (await self.db.execute(select(PublishedPost).where(PublishedPost.content_post_id == content_id)))
                .scalars()
                .first()
            )
            if published is not None:
                metric = await self.repo.latest_metrics(published.id)
                if metric is not None:
                    entry["metrics"].setdefault("impressions", 0)
                    if metric.impressions is not None:
                        entry["metrics"]["impressions"] += metric.impressions
        for trend_id, data in grouped.items():
            items.append(
                TrendPerformanceItem(
                    trend_id=trend_id, title=data["title"], posts=data["posts"], metrics=data["metrics"]
                )
            )
        return items

    async def snapshots(
        self, workspace_id: uuid.UUID, date_from: datetime | None = None, date_to: datetime | None = None
    ) -> list[SnapshotRead]:
        start, end = period_bounds(date_from, date_to)
        return [SnapshotRead.model_validate(item) for item in await self.repo.snapshots(workspace_id, start, end)]

    async def sync(self, workspace_id: uuid.UUID) -> AnalyticsSyncResponse:
        """Refresh metrics from platform APIs and create a daily snapshot.

        We never estimate metrics. Platforms currently return an explicit
        'unavailable' response unless approved analytics permissions exist.
        """
        now = datetime.now(UTC)
        start = now - __import__("datetime").timedelta(days=90)
        published = await self.repo.published_posts(workspace_id, start, now)
        unavailable: set[str] = set()
        checked = 0
        created = 0
        for item, _post in published:
            checked += 1
            account = await SocialAccountService(self.db).get(workspace_id, item.social_account_id)
            try:
                token = await SocialAccountService(self.db).access_token(account)
                publisher = get_publisher(account.platform)
                data = await publisher.fetch_post_metrics(access_token=token, external_post_id=item.external_post_id)
            except SocialIntegrationError as exc:
                data = {"available": False, "reason": str(exc), "unavailable_metrics": ALL_METRICS}
            if not data.get("available"):
                unavailable.update(data.get("unavailable_metrics", ALL_METRICS))
                if await self.repo.latest_metrics(item.id) is None:
                    self.db.add(
                        PostAnalytics(
                            workspace_id=workspace_id,
                            published_post_id=item.id,
                            measured_at=now,
                            unavailable_metrics=sorted(set(data.get("unavailable_metrics", ALL_METRICS))),
                            raw={"reason": data.get("reason")},
                            source=account.platform,
                        )
                    )
                    created += 1
                continue
            metrics = {
                "impressions": data.get("impressions"),
                "reactions": data.get("reactions"),
                "comments": data.get("comments"),
                "reposts": data.get("reposts"),
                "clicks": data.get("clicks"),
                "engagement_rate": data.get("engagement_rate"),
            }
            self.db.add(
                PostAnalytics(
                    workspace_id=workspace_id,
                    published_post_id=item.id,
                    measured_at=now,
                    raw=data,
                    source=account.platform,
                    unavailable_metrics=data.get("unavailable_metrics", []),
                    **metrics,
                )
            )
            for name, value in metrics.items():
                if value is not None:
                    self.db.add(
                        EngagementMetric(
                            workspace_id=workspace_id,
                            published_post_id=item.id,
                            metric_name=name,
                            value=float(value),
                            measured_at=now,
                        )
                    )
            created += 1
        await self.db.flush()
        overview = await self.overview(workspace_id)
        snapshot_date = now.date()
        existing = (
            await self.db.execute(
                __import__("sqlalchemy")
                .select(AnalyticsSnapshot)
                .where(
                    AnalyticsSnapshot.workspace_id == workspace_id,
                    AnalyticsSnapshot.snapshot_date == snapshot_date,
                    AnalyticsSnapshot.period == "daily",
                )
            )
        ).scalar_one_or_none()
        metrics_payload = overview.model_dump(mode="json")
        if existing is None:
            self.db.add(
                AnalyticsSnapshot(
                    workspace_id=workspace_id,
                    snapshot_date=snapshot_date,
                    period="daily",
                    metrics=metrics_payload,
                )
            )
        else:
            existing.metrics = metrics_payload
        await self.db.commit()
        return AnalyticsSyncResponse(
            checked_posts=checked,
            snapshots_created=1,
            unavailable_metrics=sorted(unavailable),
            message=(
                "Metrics refreshed. Some platform metrics are unavailable without approved analytics access."
                if unavailable
                else "Metrics refreshed from platform APIs."
            ),
        )
