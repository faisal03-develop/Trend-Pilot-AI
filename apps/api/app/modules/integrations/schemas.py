from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class LinkedInConnectResponse(BaseModel):
    authorization_url: str
    state: str
    expires_at: datetime


class SocialAccountRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    workspace_id: uuid.UUID
    platform: str
    external_account_id: str
    display_name: str | None
    avatar_url: str | None
    account_type: str | None
    status: str
    scopes: list[str]
    token_expires_at: datetime | None
    last_synced_at: datetime | None
    capabilities: dict[str, Any]
    created_at: datetime


class IntegrationStatus(BaseModel):
    platform: str
    configured: bool
    enabled: bool
    connected_accounts: int
    capabilities: dict[str, Any] = Field(default_factory=dict)
    notes: str | None = None


class SourceIntegrationStatus(BaseModel):
    source_id: uuid.UUID
    source_type: str
    name: str
    status: str
    is_enabled: bool
    last_sync_at: datetime | None
    last_error: str | None
    rate_limit_info: dict[str, Any] = Field(default_factory=dict)
