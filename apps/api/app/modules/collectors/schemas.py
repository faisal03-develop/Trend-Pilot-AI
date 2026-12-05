from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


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


class CollectAllResponse(BaseModel):
    jobs_queued: int
    job_ids: list[uuid.UUID]
    message: str
