from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AIUsageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    provider: str
    model: str
    request_type: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    estimated_cost: float
    duration_ms: int
    status: str
    created_at: datetime


class AIUsageSummary(BaseModel):
    total_requests: int
    total_tokens: int
    estimated_cost: float
    by_request_type: dict[str, int]


class AIGenerationJobRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    job_type: str
    status: str
    provider: str
    model: str
    error_message: str | None
    input_tokens: int
    output_tokens: int
    estimated_cost: float
    started_at: datetime | None
    finished_at: datetime | None
    created_at: datetime


class AIStatus(BaseModel):
    provider: str
    configured: bool
    text_model: str
    image_model: str
    notes: str | None = None
