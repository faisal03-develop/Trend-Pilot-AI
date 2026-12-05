"""Transparent, explainable trend scoring.

T = 0.30M + 0.25R + 0.20E + 0.15C + 0.10N

All components are normalized to 0-100. Missing metrics are recorded and their
weights are redistributed across available components rather than silently
treated as zero.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Any

from app.core.config import settings
from app.shared.utils.normalization import tokenize

SOURCE_CREDIBILITY: dict[str, float] = {
    "hackernews": 0.82,
    "rss": 0.70,
    "news": 0.76,
    "reddit": 0.52,
    "google_trends": 0.65,
}


@dataclass(slots=True)
class TrendInputItem:
    title: str
    content: str | None
    source_type: str
    published_at: datetime
    engagement: dict[str, Any]
    is_duplicate: bool = False


@dataclass(slots=True)
class ScoreResult:
    score: float
    momentum: float
    relevance: float
    engagement: float
    credibility: float
    novelty: float
    breakdown: dict[str, Any] = field(default_factory=dict)
    observed_at: datetime = field(default_factory=lambda: datetime.now(UTC))


def _clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, value))


def _as_utc(value: datetime) -> datetime:
    return value if value.tzinfo else value.replace(tzinfo=UTC)


def _engagement_value(item: TrendInputItem) -> float | None:
    # Only use platform-specific normalized fields; never compare raw HN to Reddit.
    key_candidates = {
        "hackernews": ("hn_score", "score"),
        "reddit": ("reddit_score", "score"),
    }.get(item.source_type, ("score",))
    for key in key_candidates:
        value = item.engagement.get(key)
        if isinstance(value, (int, float)):
            return float(value)
    return None


def normalize_engagement(items: list[TrendInputItem]) -> tuple[float | None, dict[str, Any]]:
    """Percentile-normalize engagement within each source, then average."""
    by_source: dict[str, list[float]] = {}
    for item in items:
        value = _engagement_value(item)
        if value is not None:
            by_source.setdefault(item.source_type, []).append(value)
    if not by_source:
        return None, {"available_sources": []}
    source_scores: dict[str, float] = {}
    for source_type, values in by_source.items():
        sorted_values = sorted(values)
        if len(sorted_values) == 1:
            source_scores[source_type] = 65.0 if sorted_values[0] > 0 else 25.0
            continue
        scores = []
        for value in values:
            rank = sum(1 for candidate in sorted_values if candidate <= value)
            scores.append((rank - 1) / (len(sorted_values) - 1) * 100)
        source_scores[source_type] = sum(scores) / len(scores)
    return round(sum(source_scores.values()) / len(source_scores), 2), {
        "by_source": {source: round(value, 2) for source, value in source_scores.items()}
    }


def compute_momentum(items: list[TrendInputItem], now: datetime) -> tuple[float | None, dict[str, Any]]:
    now = _as_utc(now)
    recent_window = timedelta(hours=24)
    prior_window = timedelta(hours=48)
    recent = 0
    prior = 0
    for item in items:
        published = _as_utc(item.published_at)
        age = now - published
        if timedelta(0) <= age <= recent_window:
            recent += 1
        elif recent_window < age <= prior_window:
            prior += 1
    if recent == 0 and prior == 0:
        return None, {"recent_count": 0, "prior_count": 0, "reason": "no_recent_activity"}
    if prior == 0:
        momentum = 70.0 + min(recent, 10) * 3.0
        rate = None
    else:
        rate = (recent - prior) / prior
        momentum = _clamp(50.0 + rate * 35.0)
    return round(_clamp(momentum), 2), {
        "recent_count": recent,
        "prior_count": prior,
        "rate_of_change": round(rate, 4) if rate is not None else None,
    }


def compute_relevance(items: list[TrendInputItem], keywords: list[str]) -> tuple[float | None, dict[str, Any]]:
    if not keywords:
        return 50.0, {"reason": "no_keywords_configured"}
    keyword_set = set(keywords)
    matched = 0
    for item in items:
        tokens = set(tokenize(f"{item.title} {item.content or ''}"))
        if tokens & keyword_set:
            matched += 1
    return round(matched / max(len(items), 1) * 100, 2), {"matched_items": matched, "total_items": len(items)}


def compute_credibility(items: list[TrendInputItem]) -> tuple[float, dict[str, Any]]:
    if not items:
        return 0.0, {"by_source": {}}
    by_source: dict[str, float] = {}
    for item in items:
        base = SOURCE_CREDIBILITY.get(item.source_type, 0.6)
        # Slight boost for longer, substantive items.
        substance = min(len(item.content or item.title) / 4000, 1.0)
        by_source[item.source_type] = max(by_source.get(item.source_type, 0), base * (0.85 + 0.15 * substance))
    score = sum(by_source.values()) / len(by_source) * 100
    return round(_clamp(score), 2), {"by_source": {k: round(v * 100, 2) for k, v in by_source.items()}}


def compute_novelty(
    items: list[TrendInputItem], first_seen_at: datetime, now: datetime
) -> tuple[float, dict[str, Any]]:
    if not items:
        return 0.0, {}
    unique_ratio = sum(1 for item in items if not item.is_duplicate) / len(items)
    age_hours = max((_as_utc(now) - _as_utc(first_seen_at)).total_seconds() / 3600, 0)
    recency = _clamp(100 - age_hours * (100 / 168))  # linear decay across 7 days
    score = unique_ratio * 70 + (recency / 100) * 30
    return round(_clamp(score), 2), {
        "unique_ratio": round(unique_ratio, 3),
        "age_hours": round(age_hours, 2),
        "recency_score": round(recency, 2),
    }


def score_trend(
    *,
    items: list[TrendInputItem],
    keywords: list[str],
    first_seen_at: datetime,
    now: datetime | None = None,
    weights: dict[str, float] | None = None,
) -> ScoreResult:
    now = now or datetime.now(UTC)
    weights = weights or {
        "momentum": settings.trend_weight_momentum,
        "relevance": settings.trend_weight_relevance,
        "engagement": settings.trend_weight_engagement,
        "credibility": settings.trend_weight_credibility,
        "novelty": settings.trend_weight_novelty,
    }
    total_weight = sum(weights.values()) or 1.0
    weights = {key: value / total_weight for key, value in weights.items()}

    momentum, momentum_meta = compute_momentum(items, now)
    relevance, relevance_meta = compute_relevance(items, keywords)
    engagement, engagement_meta = normalize_engagement(items)
    credibility, credibility_meta = compute_credibility(items)
    novelty, novelty_meta = compute_novelty(items, first_seen_at, now)

    components = {
        "momentum": momentum,
        "relevance": relevance,
        "engagement": engagement,
        "credibility": credibility,
        "novelty": novelty,
    }
    available = {key: value for key, value in components.items() if value is not None}
    missing = [key for key, value in components.items() if value is None]
    available_weight = sum(weights[key] for key in available) or 1.0
    score = sum(value * (weights[key] / available_weight) for key, value in available.items())

    breakdown = {
        "formula": "T = 0.30M + 0.25R + 0.20E + 0.15C + 0.10N",
        "weights": {key: round(value, 4) for key, value in weights.items()},
        "components": {
            "momentum": None if momentum is None else round(momentum, 2),
            "relevance": None if relevance is None else round(relevance, 2),
            "engagement": None if engagement is None else round(engagement, 2),
            "credibility": round(credibility, 2),
            "novelty": round(novelty, 2),
        },
        "component_meta": {
            "momentum": momentum_meta,
            "relevance": relevance_meta,
            "engagement": engagement_meta,
            "credibility": credibility_meta,
            "novelty": novelty_meta,
        },
        "missing_metrics": missing,
        "weights_renormalized_over": list(available.keys()),
        "item_count": len(items),
        "calculated_at": now.isoformat(),
    }
    return ScoreResult(
        score=round(_clamp(score), 2),
        momentum=momentum if momentum is not None else 0.0,
        relevance=relevance if relevance is not None else 0.0,
        engagement=engagement if engagement is not None else 0.0,
        credibility=credibility,
        novelty=novelty,
        breakdown=breakdown,
        observed_at=now,
    )


def log_scale(value: float) -> float:
    return math.log1p(max(value, 0))
