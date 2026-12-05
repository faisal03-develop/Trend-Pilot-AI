from __future__ import annotations

from datetime import UTC, datetime, timedelta

from app.modules.trends.lifecycle import LifecycleInput, determine_lifecycle
from app.modules.trends.scoring import TrendInputItem, score_trend
from app.shared.enums.status import TrendLifecycle


def make_item(hours_ago: float, score: int = 100, source_type: str = "hackernews") -> TrendInputItem:
    return TrendInputItem(
        title="AI agents reshape software teams",
        content="A detailed discussion about AI agents and developer tooling.",
        source_type=source_type,
        published_at=datetime.now(UTC) - timedelta(hours=hours_ago),
        engagement={"hn_score": score, "score": score},
    )


def test_score_is_bounded_and_explainable():
    now = datetime.now(UTC)
    result = score_trend(
        items=[make_item(1), make_item(5, 50), make_item(30, 10)],
        keywords=["ai", "agents"],
        first_seen_at=now - timedelta(hours=30),
        now=now,
    )
    assert 0 <= result.score <= 100
    assert result.breakdown["formula"].startswith("T = 0.30M")
    assert set(result.breakdown["components"]) == {"momentum", "relevance", "engagement", "credibility", "novelty"}
    assert result.breakdown["calculated_at"]


def test_missing_engagement_is_renormalized_not_zeroed():
    now = datetime.now(UTC)
    items = [
        TrendInputItem(
            title="RSS story",
            content="x" * 100,
            source_type="rss",
            published_at=now,
            engagement={},
        )
    ]
    result = score_trend(items=items, keywords=["rss"], first_seen_at=now, now=now)
    assert "engagement" in result.breakdown["missing_metrics"]
    assert result.score > 0


def test_lifecycle_growing_and_declining():
    now = datetime.now(UTC)
    growing = determine_lifecycle(
        LifecycleInput(
            momentum=80,
            score=70,
            observation_count=3,
            first_seen_at=now - timedelta(hours=30),
            recent_count=10,
            prior_count=2,
            now=now,
        )
    )
    assert growing == TrendLifecycle.GROWING
    declining = determine_lifecycle(
        LifecycleInput(
            momentum=20,
            score=40,
            observation_count=5,
            first_seen_at=now - timedelta(hours=50),
            recent_count=1,
            prior_count=10,
            now=now,
        )
    )
    assert declining == TrendLifecycle.DECLINING
