"""Lifecycle classification from observed volume, momentum and age."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

from app.shared.enums.status import TrendLifecycle


@dataclass(slots=True)
class LifecycleInput:
    momentum: float | None
    score: float
    observation_count: int
    first_seen_at: datetime
    recent_count: int
    prior_count: int
    now: datetime


def determine_lifecycle(data: LifecycleInput) -> TrendLifecycle:
    now = data.now if data.now.tzinfo else data.now.replace(tzinfo=UTC)
    first_seen = data.first_seen_at if data.first_seen_at.tzinfo else data.first_seen_at.replace(tzinfo=UTC)
    age_hours = max((now - first_seen).total_seconds() / 3600, 0)
    momentum = data.momentum
    if data.observation_count <= 1 and age_hours < 12:
        return TrendLifecycle.EMERGING
    if momentum is None:
        return TrendLifecycle.DECLINING if age_hours > 48 else TrendLifecycle.EMERGING
    if data.recent_count == 0 and data.prior_count > 0:
        return TrendLifecycle.DECLINING
    if data.prior_count > 0:
        change = (data.recent_count - data.prior_count) / data.prior_count
    else:
        change = 1.0 if data.recent_count > 0 else 0.0
    if change >= 0.25 and momentum >= 55:
        return TrendLifecycle.GROWING
    if change <= -0.25 or momentum < 35:
        return TrendLifecycle.DECLINING
    if age_hours >= 24 and data.score >= 40:
        return TrendLifecycle.PEAKING
    return TrendLifecycle.EMERGING
