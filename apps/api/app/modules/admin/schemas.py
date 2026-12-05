from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class SystemSettingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    key: str
    value: dict
    description: str | None
    is_public: bool
    updated_at: datetime


class SystemSettingUpdate(BaseModel):
    value: dict
    description: str | None = Field(default=None, max_length=500)
