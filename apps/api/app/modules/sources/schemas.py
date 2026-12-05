from __future__ import annotations

import uuid
from datetime import datetime

from app.shared.enums.status import SourceType
from pydantic import BaseModel, ConfigDict, Field, field_validator

ALLOWED_SOURCE_TYPES = {str(item) for item in SourceType}


class SourceCreate(BaseModel):
    source_type: SourceType
    name: str = Field(min_length=1, max_length=160)
    description: str | None = Field(default=None, max_length=500)
    url: str | None = None
    config: dict = Field(default_factory=dict)
    is_enabled: bool = True

    @field_validator("config")
    @classmethod
    def validate_config(cls, value: dict) -> dict:
        return value or {}


class SourceUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=160)
    description: str | None = None
    url: str | None = None
    config: dict | None = None
    is_enabled: bool | None = None


class SourceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    workspace_id: uuid.UUID
    source_type: str
    name: str
    description: str | None
    url: str | None
    config: dict
    is_enabled: bool
    status: str
    last_sync_at: datetime | None
    last_success_at: datetime | None
    last_error: str | None
    rate_limit_info: dict
    created_at: datetime


class SourceConfigRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    source_id: uuid.UUID
    version: int
    config: dict
    is_active: bool
    created_at: datetime


class SyncLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    source_id: uuid.UUID | None
    status: str
    started_at: datetime | None
    finished_at: datetime | None
    items_fetched: int
    items_created: int
    items_updated: int
    items_skipped: int
    error_message: str | None
    created_at: datetime


class CollectResponse(BaseModel):
    job_id: uuid.UUID
    status: str
    message: str
