from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import Any

from app.core.database import Base, JSONType, TimestampMixin, UUIDPrimaryKeyMixin, WorkspaceScopedMixin
from sqlalchemy import Date, DateTime, Float, ForeignKey, Index, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import Uuid


class PostAnalytics(UUIDPrimaryKeyMixin, TimestampMixin, WorkspaceScopedMixin, Base):
    __tablename__ = "post_analytics"
    __table_args__ = (
        UniqueConstraint("published_post_id", "measured_at", name="uq_post_analytics_post_measured"),
        Index("ix_post_analytics_workspace_measured", "workspace_id", "measured_at"),
    )

    published_post_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("published_posts.id", ondelete="CASCADE"), index=True, nullable=False
    )
    measured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True, nullable=False)
    impressions: Mapped[int | None] = mapped_column(Integer)
    reactions: Mapped[int | None] = mapped_column(Integer)
    comments: Mapped[int | None] = mapped_column(Integer)
    reposts: Mapped[int | None] = mapped_column(Integer)
    clicks: Mapped[int | None] = mapped_column(Integer)
    engagement_rate: Mapped[float | None] = mapped_column(Float)
    raw: Mapped[dict[str, Any]] = mapped_column(JSONType, default=dict, nullable=False)
    source: Mapped[str] = mapped_column(String(32), default="linkedin", nullable=False)
    unavailable_metrics: Mapped[list[str]] = mapped_column(JSONType, default=list, nullable=False)


class AnalyticsSnapshot(UUIDPrimaryKeyMixin, TimestampMixin, WorkspaceScopedMixin, Base):
    __tablename__ = "analytics_snapshots"
    __table_args__ = (
        UniqueConstraint("workspace_id", "snapshot_date", "period", name="uq_snapshots_workspace_date_period"),
    )

    snapshot_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    period: Mapped[str] = mapped_column(String(32), default="daily", nullable=False)
    metrics: Mapped[dict[str, Any]] = mapped_column(JSONType, default=dict, nullable=False)


class EngagementMetric(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "engagement_metrics"
    __table_args__ = (
        Index("ix_engagement_metrics_post_metric_time", "published_post_id", "metric_name", "measured_at"),
    )

    workspace_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), index=True, nullable=False
    )
    published_post_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("published_posts.id", ondelete="CASCADE"), index=True, nullable=False
    )
    metric_name: Mapped[str] = mapped_column(String(64), nullable=False)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    measured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True, nullable=False)


class TrendPerformance(UUIDPrimaryKeyMixin, TimestampMixin, WorkspaceScopedMixin, Base):
    __tablename__ = "trend_performance"

    trend_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("trends.id", ondelete="SET NULL"), index=True
    )
    content_post_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("content_posts.id", ondelete="SET NULL"), index=True
    )
    published_post_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("published_posts.id", ondelete="SET NULL"), index=True
    )
    metrics: Mapped[dict[str, Any]] = mapped_column(JSONType, default=dict, nullable=False)
    measured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True, nullable=False)
