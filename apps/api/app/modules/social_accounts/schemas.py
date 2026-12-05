from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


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
    scopes: list[str] = Field(default_factory=list)
    token_expires_at: datetime | None
    last_synced_at: datetime | None
    last_error: str | None
    capabilities: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime


class AuthorizeResponse(BaseModel):
    authorization_url: str
    state: str
    expires_in: int


class ConnectCallbackResponse(BaseModel):
    connected: bool
    account: SocialAccountRead | None = None
    message: str


class PlatformStatus(BaseModel):
    platform: str
    configured: bool
    connected_accounts: int = 0
    api_version: str | None = None
    scopes: list[str] = Field(default_factory=list)
    requires_public_media: bool = False
    notes: str | None = None


class IntegrationStatusRead(BaseModel):
    ai: dict[str, Any]
    storage: dict[str, Any]
    email: dict[str, Any]
    platforms: list[PlatformStatus]
    data_sources: list[dict[str, Any]]
