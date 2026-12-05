from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class WorkspaceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    slug: str | None = Field(default=None, max_length=180)
    description: str | None = Field(default=None, max_length=1000)
    timezone: str = "UTC"


class WorkspaceUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=160)
    description: str | None = Field(default=None, max_length=1000)
    timezone: str | None = None
    settings: dict | None = None


class WorkspaceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    name: str
    slug: str
    description: str | None
    owner_id: uuid.UUID
    timezone: str
    is_active: bool
    settings: dict
    created_at: datetime
    role: str | None = None
    member_count: int | None = None


class MemberRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    workspace_id: uuid.UUID
    user_id: uuid.UUID
    role: str
    is_active: bool
    joined_at: datetime | None
    created_at: datetime
    user_email: str | None = None
    user_name: str | None = None


class MemberUpdate(BaseModel):
    role: str = Field(pattern="^(owner|admin|editor|approver|viewer)$")


class InvitationCreate(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    role: str = Field(default="viewer", pattern="^(admin|editor|approver|viewer)$")


class InvitationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    workspace_id: uuid.UUID
    email: str
    role: str
    status: str
    expires_at: datetime
    accepted_at: datetime | None
    created_at: datetime
    invite_token: str | None = None


class InvitationAccept(BaseModel):
    token: str = Field(min_length=10)
