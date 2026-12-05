from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ApprovalCommentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    approval_id: uuid.UUID
    author_id: uuid.UUID | None
    body: str
    created_at: datetime


class ApprovalHistoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    action: str
    actor_id: uuid.UUID | None
    from_status: str | None
    to_status: str
    comment: str | None
    created_at: datetime


class ApprovalRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    workspace_id: uuid.UUID
    content_post_id: uuid.UUID
    content_version_id: uuid.UUID
    status: str
    requested_by_id: uuid.UUID | None
    assigned_to_id: uuid.UUID | None
    decided_by_id: uuid.UUID | None
    decision_note: str | None
    requested_at: datetime
    decided_at: datetime | None
    invalidated_at: datetime | None
    content_hash: str
    created_at: datetime
    content_title: str | None = None
    history: list[ApprovalHistoryRead] = Field(default_factory=list)
    comments: list[ApprovalCommentRead] = Field(default_factory=list)


class DecisionRequest(BaseModel):
    comment: str | None = Field(default=None, max_length=4000)


class CommentCreate(BaseModel):
    body: str = Field(min_length=1, max_length=4000)
