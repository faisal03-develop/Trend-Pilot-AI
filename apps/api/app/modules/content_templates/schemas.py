from __future__ import annotations

import uuid

from pydantic import BaseModel, ConfigDict, Field


class ContentTemplateRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    workspace_id: uuid.UUID | None
    name: str
    format: str
    description: str | None
    structure: dict
    is_system: bool


class ContentTemplateCreate(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    format: str = "text"
    description: str | None = None
    structure: dict = Field(default_factory=dict)
