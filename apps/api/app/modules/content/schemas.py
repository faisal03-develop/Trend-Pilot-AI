from __future__ import annotations

import uuid
from datetime import datetime

from app.shared.enums.status import ContentFormat
from pydantic import BaseModel, ConfigDict, Field, field_validator


class IdeaGenerateRequest(BaseModel):
    trend_id: uuid.UUID | None = None
    research_report_id: uuid.UUID | None = None
    custom_topic: str | None = Field(default=None, max_length=500)
    count: int = Field(default=5, ge=1, le=10)
    writing_style: str = "professional"

    @field_validator("custom_topic")
    @classmethod
    def require_context(cls, value, info):
        if not value and not info.data.get("trend_id") and not info.data.get("research_report_id"):
            raise ValueError("Provide trend_id, research_report_id or custom_topic")
        return value


class IdeaRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    trend_id: uuid.UUID | None
    research_report_id: uuid.UUID | None
    title: str
    angle: str | None
    rationale: str | None
    target_audience: str | None
    format_suggestion: str | None
    status: str
    score: float
    created_at: datetime


class ContentGenerateRequest(BaseModel):
    trend_id: uuid.UUID | None = None
    research_report_id: uuid.UUID | None = None
    custom_topic: str | None = Field(default=None, max_length=1000)
    idea_id: uuid.UUID | None = None
    content_angle: str | None = Field(default=None, max_length=500)
    format: ContentFormat = ContentFormat.TEXT
    writing_style: str = Field(
        default="professional", pattern="^(professional|educational|conversational|analytical|thought_leadership)$"
    )
    target_audience: str | None = Field(default=None, max_length=255)
    tone: str | None = Field(default=None, max_length=120)
    additional_instructions: str | None = Field(default=None, max_length=2000)


class ContentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    body: str = Field(min_length=1)
    hook: str | None = None
    conclusion: str | None = None
    call_to_action: str | None = None
    hashtags: list[str] = Field(default_factory=list)
    format: ContentFormat = ContentFormat.TEXT
    content_angle: str | None = Field(default=None, max_length=500)
    suggested_audience: str | None = Field(default=None, max_length=255)
    writing_style: str = Field(
        default="professional", pattern="^(professional|educational|conversational|analytical|thought_leadership)$"
    )
    sources: list[dict] = Field(default_factory=list)


class ContentUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=500)
    body: str | None = None
    hook: str | None = None
    conclusion: str | None = None
    call_to_action: str | None = None
    hashtags: list[str] | None = None
    content_angle: str | None = None
    suggested_audience: str | None = None
    editorial_notes: str | None = None
    change_summary: str | None = Field(default=None, max_length=500)


class ContentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    workspace_id: uuid.UUID
    trend_id: uuid.UUID | None
    research_report_id: uuid.UUID | None
    idea_id: uuid.UUID | None
    title: str
    format: str
    status: str
    body: str | None
    hook: str | None
    conclusion: str | None
    call_to_action: str | None
    hashtags: list[str]
    sources: list[dict]
    content_angle: str | None
    suggested_audience: str | None
    editorial_notes: str | None
    writing_style: str
    quality_score: float
    quality_report: dict
    current_version_id: uuid.UUID | None
    approved_version_id: uuid.UUID | None
    scheduled_at: datetime | None
    published_at: datetime | None
    created_at: datetime
    updated_at: datetime


class ContentVersionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    content_post_id: uuid.UUID
    version: int
    title: str
    body: str | None
    hook: str | None
    conclusion: str | None
    call_to_action: str | None
    hashtags: list[str]
    change_summary: str | None
    content_hash: str
    is_approved: bool
    created_by_id: uuid.UUID | None
    created_at: datetime


class ContentSourceInput(BaseModel):
    raw_item_id: uuid.UUID | None = None
    url: str | None = None
    title: str | None = None
    citation: str | None = None


class SubmitReviewRequest(BaseModel):
    approver_id: uuid.UUID | None = None
    note: str | None = Field(default=None, max_length=2000)


class ContentStats(BaseModel):
    total: int
    by_status: dict[str, int]
    by_format: dict[str, int]
