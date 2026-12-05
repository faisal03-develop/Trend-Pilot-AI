"""Configurable RSS/Atom collector using feedparser."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from typing import Any, ClassVar
from urllib.parse import parse_qs, quote_plus, urlparse

import feedparser

from app.integrations.data_sources.base import BaseCollector, CollectedItem, CollectorError, TransientCollectorError
from app.shared.utils.normalization import normalize_url, truncate


def _entry_datetime(entry: Any) -> datetime | None:
    for attr in ("published_parsed", "updated_parsed"):
        value = getattr(entry, attr, None) or (entry.get(attr) if isinstance(entry, dict) else None)
        if value:
            try:
                return datetime(value[0], value[1], value[2], value[3], value[4], value[5], tzinfo=UTC)
            except (TypeError, ValueError):
                continue
    return None


def _google_trends_geo(feed_url: str) -> str | None:
    """Return the geo for Google's public daily-trends RSS feed, else None.

    Google does not offer a general Trends API. Its RSS feed is a public,
    documented feed, so we ingest it through the normal RSS pipeline and
    synthesize a unique search URL per trend item.
    """

    parsed = urlparse(feed_url)
    if not parsed.netloc.endswith("trends.google.com"):
        return None
    return (parse_qs(parsed.query).get("geo") or ["US"])[0].upper()


def _approx_traffic(value: Any) -> int | None:
    if value is None:
        return None
    digits = "".join(char for char in str(value) if char.isdigit())
    return int(digits) if digits else None


class RSSCollector(BaseCollector):
    source_type = "rss"
    required_config: ClassVar[tuple[str, ...]] = ()

    def __init__(self, timeout: float = 20.0) -> None:
        self.timeout = timeout

    @classmethod
    def validate_config(cls, config: dict[str, Any], source_url: str | None = None) -> dict[str, Any]:
        urls = config.get("feed_urls") or ([config.get("feed_url")] if config.get("feed_url") else [])
        if source_url:
            urls = [source_url, *urls]
        if not urls:
            raise CollectorError("RSS sources require at least one feed URL")
        return config

    async def collect(self, *, source_id: str, config: dict[str, Any], url: str | None = None) -> list[CollectedItem]:
        feed_urls: list[str] = list(config.get("feed_urls") or [])
        if config.get("feed_url"):
            feed_urls.append(config["feed_url"])
        if url:
            feed_urls.insert(0, url)
        feed_urls = list(dict.fromkeys(feed_urls))
        if not feed_urls:
            raise CollectorError("No RSS feed URL configured")
        limit = max(1, min(int(config.get("limit", 50)), 200))
        items: list[CollectedItem] = []
        for feed_url in feed_urls:
            parsed = await asyncio.to_thread(feedparser.parse, feed_url)
            if getattr(parsed, "bozo", False) and not getattr(parsed, "entries", None):
                raise TransientCollectorError(
                    f"Unable to parse RSS feed {feed_url}: {getattr(parsed, 'bozo_exception', 'unknown error')}"
                )
            feed_title = getattr(parsed.feed, "title", None) or urlparse(feed_url).netloc
            geo = _google_trends_geo(feed_url)
            for entry in parsed.entries[:limit]:
                title = entry.get("title") or "(untitled)"
                if geo:
                    # Every Google Trends RSS item shares the same feed link.
                    # Use the trend title for identity and a real search URL so
                    # items do not collapse into a single deduplicated row.
                    external_id = f"google-trends:{geo}:{title}"
                    link = f"https://trends.google.com/trends/explore?geo={geo}&q={quote_plus(title)}"
                    news_title = entry.get("ht_news_item_title")
                    engagement: dict[str, Any] = {}
                    traffic = _approx_traffic(entry.get("ht_approx_traffic"))
                    if traffic is not None:
                        engagement["google_trends_approx_traffic"] = traffic
                    metadata = {
                        "feed_url": feed_url,
                        "feed_title": feed_title,
                        "provider": "google_trends_rss",
                        "geo": geo,
                        "approx_traffic": entry.get("ht_approx_traffic"),
                        "news_title": news_title,
                        "news_url": entry.get("ht_news_item_url"),
                        "news_source": entry.get("ht_news_item_source"),
                        "picture": entry.get("ht_picture"),
                        "tags": [],
                    }
                    content = news_title or entry.get("summary")
                    summary = news_title
                else:
                    link = normalize_url(entry.get("link") or entry.get("id") or "")
                    external_id = entry.get("id") or link or title
                    content = entry.get("summary") or entry.get("description")
                    if not content and entry.get("content"):
                        try:
                            content = entry["content"][0].get("value")
                        except (IndexError, KeyError, TypeError):
                            content = None
                    summary = entry.get("summary")
                    engagement = {}
                    metadata = {
                        "feed_url": feed_url,
                        "feed_title": feed_title,
                        "tags": [tag.get("term") for tag in entry.get("tags", []) if tag.get("term")],
                    }
                items.append(
                    CollectedItem(
                        external_id=str(external_id),
                        source_id=source_id,
                        title=title,
                        content=truncate(content, 20000),
                        summary=truncate(summary, 2000),
                        url=link or None,
                        author=entry.get("author"),
                        published_at=_entry_datetime(entry),
                        engagement=engagement,
                        metadata=metadata,
                    ).normalize()
                )
        return items
