from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class RawItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    workspace_id: uuid.UUID
    source_id: uuid.UUID
    external_id: str
    title: str
    url: str | None
    author: str | None
    published_at: datetime | None
    collected_at: datetime
    engagement: dict[str, Any] = Field(default_factory=dict)
    trend_id: uuid.UUID | None
    is_duplicate: bool


class CollectionJobRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    workspace_id: uuid.UUID
    source_id: uuid.UUID | None
    status: str
    trigger: str
    items_found: int
    items_created: int
    items_updated: int
    items_skipped: int
    error_message: str | None
    started_at: datetime | None
    finished_at: datetime | None
    created_at: datetime


class CollectionErrorRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    workspace_id: uuid.UUID
    collection_job_id: uuid.UUID | None
    source_id: uuid.UUID | None
    error_type: str
    message: str
    retryable: bool
    occurred_at: datetime
