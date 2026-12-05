"""Metric aggregation with explicit nulls for unavailable values."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

from app.modules.analytics.models import PostAnalytics


def _sum_defined(values: list[int | None]) -> int | None:
    present = [value for value in values if value is not None]
    return sum(present) if present else None


def _avg_defined(values: list[float | None]) -> float | None:
    present = [value for value in values if value is not None]
    return round(sum(present) / len(present), 4) if present else None


def aggregate_metrics(rows: list[PostAnalytics]) -> dict[str, Any]:
    if not rows:
        return {
            "impressions": None,
            "reactions": None,
            "comments": None,
            "reposts": None,
            "clicks": None,
            "engagement_rate": None,
            "unavailable_metrics": ["impressions", "reactions", "comments", "reposts", "clicks", "engagement_rate"],
        }
    unavailable: set[str] = set()
    for row in rows:
        unavailable.update(row.unavailable_metrics or [])
    return {
        "impressions": _sum_defined([row.impressions for row in rows]),
        "reactions": _sum_defined([row.reactions for row in rows]),
        "comments": _sum_defined([row.comments for row in rows]),
        "reposts": _sum_defined([row.reposts for row in rows]),
        "clicks": _sum_defined([row.clicks for row in rows]),
        "engagement_rate": _avg_defined([row.engagement_rate for row in rows]),
        "unavailable_metrics": sorted(unavailable),
    }


def period_bounds(date_from: datetime | None, date_to: datetime | None, days: int = 30) -> tuple[datetime, datetime]:
    end = date_to or datetime.now(UTC)
    start = date_from or (end - timedelta(days=days))
    if start.tzinfo is None:
        start = start.replace(tzinfo=UTC)
    if end.tzinfo is None:
        end = end.replace(tzinfo=UTC)
    return start, end
