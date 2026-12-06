from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class PublishRequest(BaseModel):
    content_id: uuid.UUID
    social_account_id: uuid.UUID
    idempotency_key: str | None = Field(default=None, max_length=128)
    confirm: bool = Field(default=True, description="Explicit human confirmation of publishing")


class ScheduleRequest(BaseModel):
    content_id: uuid.UUID
    social_account_id: uuid.UUID
    scheduled_for: datetime
    timezone: str = "UTC"
    idempotency_key: str | None = Field(default=None, max_length=128)


class RescheduleRequest(BaseModel):
    scheduled_for: datetime
    timezone: str | None = None


class ScheduledPostRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    workspace_id: uuid.UUID
    content_post_id: uuid.UUID
    content_version_id: uuid.UUID
    social_account_id: uuid.UUID
    scheduled_for: datetime
    timezone: str
    status: str
    idempotency_key: str
    published_post_id: uuid.UUID | None
    last_error: str | None
    created_at: datetime


class PublishingJobRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    workspace_id: uuid.UUID
    scheduled_post_id: uuid.UUID | None
    content_post_id: uuid.UUID
    content_version_id: uuid.UUID
    social_account_id: uuid.UUID
    status: str
    idempotency_key: str
    attempt_count: int
    max_attempts: int
    next_attempt_at: datetime | None
    last_error: str | None
    started_at: datetime | None
    finished_at: datetime | None
    created_at: datetime
    meta: dict[str, Any] = Field(default_factory=dict)


class PublishedPostRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    workspace_id: uuid.UUID
    content_post_id: uuid.UUID
    social_account_id: uuid.UUID
    external_post_id: str
    post_url: str | None
    published_at: datetime
    status: str
    created_at: datetime
    # Denormalized display fields populated by the router so the client can
    # render a human-readable history without extra round trips.
    content_title: str | None = None
    platform: str | None = None
    format: str | None = None


class PublishResponse(BaseModel):
    job_id: uuid.UUID
    status: str
    message: str
    published_post: PublishedPostRead | None = None


class ReconcileRequest(BaseModel):
    external_post_id: str | None = None
    post_url: str | None = None
    note: str | None = None


class CalendarEntry(BaseModel):
    id: uuid.UUID
    content_id: uuid.UUID
    title: str
    scheduled_for: datetime
    timezone: str
    status: str
    social_account_id: uuid.UUID
    format: str
