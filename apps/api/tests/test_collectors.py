from __future__ import annotations

import httpx
import pytest
from app.integrations.data_sources.base import (
    CollectedItem,
    IntegrationDisabledError,
    RateLimitCollectorError,
)
from app.integrations.data_sources.hackernews import HackerNewsCollector
from app.integrations.data_sources.reddit import RedditCollector
from app.integrations.data_sources.rss import RSSCollector


def test_collected_item_normalizes_and_hashes():
    item = CollectedItem(
        external_id=" 1 ",
        source_id="s",
        title="  Hello   World ",
        content=" body ",
        url="https://example.com/post?utm_source=newsletter",
    ).normalize()
    assert item.external_id == "1"
    assert item.title == "Hello World"
    assert "utm_source" not in (item.url or "")
    assert item.dedup_key


@pytest.mark.asyncio
async def test_hackernews_uses_official_api():
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/topstories.json"):
            return httpx.Response(200, json=[1])
        if request.url.path.endswith("/item/1.json"):
            return httpx.Response(
                200,
                json={
                    "id": 1,
                    "title": "Test story",
                    "by": "alice",
                    "score": 42,
                    "descendants": 7,
                    "time": 1700000000,
                    "type": "story",
                    "url": "https://example.com/story",
                },
            )
        return httpx.Response(404)

    transport = httpx.MockTransport(handler)
    async with httpx.AsyncClient(transport=transport) as client:
        collector = HackerNewsCollector(client=client)
        items = await collector.collect(source_id="s", config={"limit": 5})
    assert len(items) == 1
    assert items[0].external_id == "1"
    assert items[0].engagement["hn_score"] == 42


@pytest.mark.asyncio
async def test_rss_collector_parses_feed(monkeypatch):
    class Parsed:
        bozo = False
        entries = [{"id": "a1", "title": "Story", "link": "https://example.com/a", "summary": "Summary"}]

        class feed:
            title = "Feed"

    monkeypatch.setattr("feedparser.parse", lambda url: Parsed())
    collector = RSSCollector()
    items = await collector.collect(source_id="s", config={"feed_urls": ["https://example.com/feed"]})
    assert len(items) == 1
    assert items[0].url == "https://example.com/a"


@pytest.mark.asyncio
async def test_rss_collector_handles_google_trends_feed(monkeypatch):
    class Parsed:
        bozo = False
        entries = [
            {
                "title": "ai agents",
                "link": "https://trends.google.com/trending/rss?geo=US",
                "ht_approx_traffic": "5000+",
                "ht_news_item_title": "AI agents are changing software teams",
                "ht_news_item_url": "https://example.com/agents",
                "ht_news_item_source": "Example News",
                "published_parsed": (2026, 12, 5, 7, 10, 0, 5, 339, 0),
            },
            {
                "title": "electric vehicles",
                "link": "https://trends.google.com/trending/rss?geo=US",
                "ht_approx_traffic": "200+",
                "published_parsed": (2026, 12, 5, 7, 10, 0, 5, 339, 0),
            },
        ]

        class feed:
            title = "Daily Search Trends"

    monkeypatch.setattr("feedparser.parse", lambda url: Parsed())
    items = await RSSCollector().collect(source_id="s", config={}, url="https://trends.google.com/trending/rss?geo=US")

    assert len(items) == 2
    first, second = items
    assert first.title == "ai agents"
    assert first.url == "https://trends.google.com/trends/explore?geo=US&q=ai+agents"
    assert first.engagement["google_trends_approx_traffic"] == 5000
    assert first.content == "AI agents are changing software teams"
    assert first.metadata["provider"] == "google_trends_rss"
    assert first.metadata["geo"] == "US"
    assert first.metadata["news_url"] == "https://example.com/agents"

    # Google Trends items share the same feed link; they must not collapse.
    assert first.dedup_key != second.dedup_key
    assert second.url.endswith("q=electric+vehicles")


@pytest.mark.asyncio
async def test_reddit_is_disabled_by_default():
    collector = RedditCollector()
    with pytest.raises(IntegrationDisabledError):
        await collector.collect(source_id="s", config={"subreddits": ["technology"]})


@pytest.mark.asyncio
async def test_rate_limit_raises_retryable_error():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(429, headers={"Retry-After": "30"})

    transport = httpx.MockTransport(handler)
    async with httpx.AsyncClient(transport=transport) as client:
        collector = HackerNewsCollector(client=client)
        with pytest.raises(RateLimitCollectorError):
            await collector.collect(source_id="s", config={})
