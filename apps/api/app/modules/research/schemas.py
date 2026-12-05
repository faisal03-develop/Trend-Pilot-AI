from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ResearchCreate(BaseModel):
    trend_id: uuid.UUID
    regenerate: bool = False
    focus: str | None = Field(default=None, max_length=1000)


class ResearchSourceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    raw_item_id: uuid.UUID | None
    source_url: str | None
    source_title: str
    source_author: str | None
    published_at: datetime | None
    credibility: float
    excerpt: str | None


class ResearchFindingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    finding_type: str
    statement: str
    confidence: float
    source_ids: list[str]


class ResearchReportRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    workspace_id: uuid.UUID
    trend_id: uuid.UUID | None
    job_id: uuid.UUID | None
    title: str
    executive_summary: str | None
    key_developments: list[dict]
    differing_viewpoints: list[dict]
    entities: list[dict]
    content_angles: list[dict]
    claims: list[dict]
    status: str
    version: int
    model: str | None
    generated_at: datetime | None
    created_at: datetime
    sources: list[ResearchSourceRead] = Field(default_factory=list)
    findings: list[ResearchFindingRead] = Field(default_factory=list)


class ResearchReportSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    trend_id: uuid.UUID | None
    title: str
    executive_summary: str | None
    status: str
    version: int
    generated_at: datetime | None
    created_at: datetime


class ResearchJobRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    trend_id: uuid.UUID | None
    status: str
    error_message: str | None
    started_at: datetime | None
    finished_at: datetime | None
    created_at: datetime
