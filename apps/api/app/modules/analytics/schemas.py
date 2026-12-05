from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, Field


class AnalyticsOverview(BaseModel):
    period_start: datetime
    period_end: datetime
    published_posts: int
    impressions: int | None = None
    reactions: int | None = None
    comments: int | None = None
    reposts: int | None = None
    clicks: int | None = None
    engagement_rate: float | None = None
    unavailable_metrics: list[str] = Field(default_factory=list)
    measured_at: datetime | None = None


class PostPerformanceItem(BaseModel):
    published_post_id: uuid.UUID
    content_post_id: uuid.UUID
    title: str | None = None
    format: str | None = None
    published_at: datetime
    metrics: dict[str, Any] = Field(default_factory=dict)


class TrendPerformanceItem(BaseModel):
    trend_id: uuid.UUID | None
    title: str | None = None
    posts: int
    metrics: dict[str, Any] = Field(default_factory=dict)


class PerformanceQuery(BaseModel):
    date_from: datetime | None = None
    date_to: datetime | None = None
    group_by: str = "date"


class SnapshotRead(BaseModel):
    id: uuid.UUID
    snapshot_date: date
    period: str
    metrics: dict[str, Any]


class AnalyticsSyncResponse(BaseModel):
    checked_posts: int
    snapshots_created: int
    unavailable_metrics: list[str] = Field(default_factory=list)
    message: str
