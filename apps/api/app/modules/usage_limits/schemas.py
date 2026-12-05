from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UsageEventRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    workspace_id: uuid.UUID
    user_id: uuid.UUID | None
    metric: str
    quantity: int
    source: str
    occurred_at: datetime


class UsageMetric(BaseModel):
    used: int
    limit: int | None
    remaining: int | None
    period: str


class UsageOverview(BaseModel):
    metrics: dict[str, UsageMetric]
    plan: str | None = None
