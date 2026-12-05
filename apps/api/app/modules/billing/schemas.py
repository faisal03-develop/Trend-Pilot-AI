from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PlanRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    slug: str
    name: str
    description: str | None
    price_cents: int
    currency: str
    billing_interval: str
    features: dict
    limits: dict
    is_active: bool
    is_public: bool


class SubscriptionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    workspace_id: uuid.UUID
    plan_id: uuid.UUID
    status: str
    payment_provider: str
    current_period_start: datetime | None
    current_period_end: datetime | None
    trial_ends_at: datetime | None
    cancel_at_period_end: bool
    plan: PlanRead | None = None


class UsageItem(BaseModel):
    metric: str
    used: int
    limit: int | None
    remaining: int | None


class UsageRead(BaseModel):
    workspace_id: uuid.UUID
    plan_slug: str
    period_start: datetime
    period_end: datetime
    items: list[UsageItem]


class InvoiceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    workspace_id: uuid.UUID
    amount_cents: int
    currency: str
    status: str
    issued_at: datetime | None
    paid_at: datetime | None
    invoice_url: str | None
    created_at: datetime
