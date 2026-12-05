from __future__ import annotations

from typing import Any

from app.integrations.data_sources.base import (
    BaseCollector,
    CollectedItem,
    CollectorError,
    IntegrationDisabledError,
    RateLimitCollectorError,
    TransientCollectorError,
)
from app.integrations.data_sources.google_trends import GoogleTrendsCollector
from app.integrations.data_sources.hackernews import HackerNewsCollector
from app.integrations.data_sources.news import NewsCollector
from app.integrations.data_sources.reddit import RedditCollector
from app.integrations.data_sources.rss import RSSCollector

COLLECTORS: dict[str, type[BaseCollector]] = {
    HackerNewsCollector.source_type: HackerNewsCollector,
    RSSCollector.source_type: RSSCollector,
    RedditCollector.source_type: RedditCollector,
    GoogleTrendsCollector.source_type: GoogleTrendsCollector,
    NewsCollector.source_type: NewsCollector,
}


def get_collector(source_type: str, **kwargs: Any) -> BaseCollector:
    try:
        collector_cls = COLLECTORS[source_type]
    except KeyError as exc:
        raise CollectorError(f"Unsupported source type: {source_type}") from exc
    return collector_cls(**kwargs)


def validate_collector_config(source_type: str, config: dict[str, Any], url: str | None = None) -> None:
    collector_cls = COLLECTORS.get(source_type)
    if collector_cls is None:
        raise CollectorError(f"Unsupported source type: {source_type}")
    collector_cls.validate_config(config, url)


def supported_collectors() -> list[dict[str, Any]]:
    return [collector.describe() for collector in COLLECTORS.values()]


__all__ = [
    "BaseCollector",
    "COLLECTORS",
    "CollectedItem",
    "CollectorError",
    "IntegrationDisabledError",
    "RateLimitCollectorError",
    "TransientCollectorError",
    "get_collector",
    "supported_collectors",
    "validate_collector_config",
]
