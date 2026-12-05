"""Source selection and provenance guarantees for the research engine."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

ALLOWED_FINDING_TYPES = {
    "verified_fact",
    "ai_interpretation",
    "unverified_claim",
    "missing_information",
}

SOURCE_TRUST = {
    "hackernews": 0.82,
    "rss": 0.70,
    "news": 0.76,
    "reddit": 0.52,
    "google_trends": 0.65,
}


def _aware(value: datetime | None) -> datetime:
    if value is None:
        return datetime.now(UTC)
    return value if value.tzinfo else value.replace(tzinfo=UTC)


def score_source(item: Any, source_type: str, now: datetime | None = None) -> float:
    now = now or datetime.now(UTC)
    trust = SOURCE_TRUST.get(source_type, 0.6)
    age_days = max((now - _aware(item.published_at)).total_seconds() / 86400, 0)
    recency = max(0.0, 1 - age_days / 30)
    substance = min(len(item.content or item.summary or item.title) / 3000, 1.0)
    duplicate_penalty = 0.35 if getattr(item, "is_duplicate", False) else 0.0
    return round(trust * 0.55 + recency * 0.30 + substance * 0.15 - duplicate_penalty, 4)


def select_research_sources(rows: list[tuple[Any, Any]], limit: int = 10) -> list[tuple[Any, Any, float]]:
    scored = [
        (item, source, score_source(item, source.source_type))
        for item, source in rows
        if not getattr(item, "is_duplicate", False)
    ]
    scored.sort(key=lambda entry: entry[2], reverse=True)
    return scored[:limit]


def citation_payload(item: Any, source: Any, credibility: float) -> dict[str, Any]:
    return {
        "raw_item_id": item.id,
        "source_url": item.url,
        "source_title": item.title,
        "source_author": item.author,
        "published_at": item.published_at,
        "credibility": credibility,
        "excerpt": (item.summary or item.content or "")[:1000] or None,
        "source_type": source.source_type,
    }


def normalize_finding_type(value: str) -> str:
    normalized = (value or "").strip().lower().replace(" ", "_").replace("-", "_")
    if normalized in ALLOWED_FINDING_TYPES:
        return normalized
    return "ai_interpretation"


def validate_source_ids(source_ids: list[str], valid_ids: set[str]) -> list[str]:
    """Drop any source ID the model invented."""
    return [source_id for source_id in source_ids if source_id in valid_ids]
