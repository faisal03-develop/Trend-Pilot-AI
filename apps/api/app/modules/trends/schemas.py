from __future__ import annotations

import uuid
from datetime import datetime

from app.shared.enums.status import TrendLifecycle
from pydantic import BaseModel, ConfigDict, Field


class ScoreBreakdown(BaseModel):
    momentum: float = 0
    relevance: float = 0
    engagement: float = 0
    credibility: float = 0
    novelty: float = 0
    weights: dict[str, float] = Field(default_factory=dict)
    missing_metrics: list[str] = Field(default_factory=list)
    explanation: str | None = None


class TrendRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    workspace_id: uuid.UUID
    category_id: uuid.UUID | None
    title: str
    slug: str
    summary: str | None
    keywords: list[str]
    lifecycle: str
    score: float
    momentum: float
    relevance: float
    engagement: float
    credibility: float
    novelty: float
    score_breakdown: dict
    first_seen_at: datetime
    last_seen_at: datetime
    observation_count: int
    source_count: int
    is_active: bool
    created_at: datetime
    is_watchlisted: bool = False


class TrendSourceRead(BaseModel):
    id: uuid.UUID
    raw_item_id: uuid.UUID
    relevance_score: float
    is_primary: bool
    added_at: datetime
    title: str | None = None
    url: str | None = None
    author: str | None = None
    published_at: datetime | None = None
    source_name: str | None = None
    source_type: str | None = None
    engagement: dict = Field(default_factory=dict)


class ObservationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    observed_at: datetime
    mention_count: int
    engagement_total: float
    source_count: int
    score: float
    lifecycle: str


class TrendCategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str | None = None
    keywords: list[str] = Field(default_factory=list)


class TrendCategoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    workspace_id: uuid.UUID | None
    name: str
    slug: str
    description: str | None
    keywords: list[str]
    is_system: bool
    is_active: bool


class WatchlistCreate(BaseModel):
    notes: str | None = Field(default=None, max_length=1000)


class WatchlistRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    trend_id: uuid.UUID
    user_id: uuid.UUID
    notes: str | None
    created_at: datetime


class RefreshResponse(BaseModel):
    trends_created: int
    trends_updated: int
    items_processed: int
    message: str


class AnalyzeResponse(BaseModel):
    trend_id: uuid.UUID
    score: float
    lifecycle: str
    score_breakdown: dict
    message: str


class TrendFilters(BaseModel):
    lifecycle: TrendLifecycle | None = None
    category_id: uuid.UUID | None = None
    min_score: float | None = Field(default=None, ge=0, le=100)
    max_score: float | None = Field(default=None, ge=0, le=100)
    search: str | None = None
    watchlisted: bool | None = None
    date_from: datetime | None = None
    date_to: datetime | None = None
    sort_by: str = "score"
