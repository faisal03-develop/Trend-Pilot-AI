from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PromptTemplateRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    workspace_id: uuid.UUID | None
    name: str
    task_type: str
    description: str | None
    is_system: bool
    created_at: datetime


class PromptVersionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    template_id: uuid.UUID
    version: int
    content: str
    variables: list[str]
    is_active: bool
    created_at: datetime
