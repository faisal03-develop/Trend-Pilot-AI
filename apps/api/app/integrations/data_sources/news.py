"""Generic news provider: publisher RSS first, optional NewsAPI.org adapter."""

from __future__ import annotations

from datetime import datetime
from typing import Any

import httpx

from app.integrations.data_sources.base import (
    BaseCollector,
    CollectedItem,
    CollectorError,
    IntegrationDisabledError,
    RateLimitCollectorError,
    TransientCollectorError,
)
from app.integrations.data_sources.rss import RSSCollector
from app.shared.utils.normalization import truncate

NEWSAPI_URL = "https://newsapi.org/v2/everything"


class NewsCollector(BaseCollector):
    source_type = "news"

    def __init__(self, client: httpx.AsyncClient | None = None, timeout: float = 25.0) -> None:
        self._client = client
        self.timeout = timeout

    @classmethod
    def validate_config(cls, config: dict[str, Any], source_url: str | None = None) -> dict[str, Any]:
        if config.get("provider") == "newsapi" and not config.get("api_key"):
            raise CollectorError("NewsAPI provider requires an api_key")
        if not config.get("feed_urls") and not config.get("feed_url") and source_url is None:
            if config.get("provider") != "newsapi":
                raise CollectorError("Configure publisher RSS feeds or a supported news API provider")
        return config

    async def collect(self, *, source_id: str, config: dict[str, Any], url: str | None = None) -> list[CollectedItem]:
        if config.get("provider") == "newsapi":
            return await self._collect_newsapi(source_id, config)
        rss_config = dict(config)
        return await RSSCollector(timeout=self.timeout).collect(source_id=source_id, config=rss_config, url=url)

    async def _collect_newsapi(self, source_id: str, config: dict[str, Any]) -> list[CollectedItem]:
        if not config.get("api_key"):
            raise IntegrationDisabledError("NewsAPI key is not configured")
        owned = self._client is None
        client = self._client or httpx.AsyncClient(timeout=self.timeout)
        params = {
            "q": config.get("query", "technology"),
            "language": config.get("language", "en"),
            "sortBy": config.get("sort_by", "publishedAt"),
            "pageSize": max(1, min(int(config.get("limit", 30)), 100)),
            "apiKey": config["api_key"],
        }
        try:
            response = await client.get(NEWSAPI_URL, params=params)
            if response.status_code == 429:
                raise RateLimitCollectorError("NewsAPI rate limit reached")
            if response.status_code >= 400:
                raise TransientCollectorError(f"NewsAPI request failed: {response.status_code}")
            articles = response.json().get("articles", [])
            items: list[CollectedItem] = []
            for article in articles:
                published = article.get("publishedAt")
                items.append(
                    CollectedItem(
                        external_id=article.get("url") or article.get("title", ""),
                        source_id=source_id,
                        title=article.get("title") or "(untitled)",
                        content=truncate(article.get("content"), 20000),
                        summary=truncate(article.get("description"), 2000),
                        url=article.get("url"),
                        author=article.get("author"),
                        published_at=datetime.fromisoformat(published.replace("Z", "+00:00")) if published else None,
                        engagement={},
                        metadata={"source": (article.get("source") or {}).get("name"), "provider": "newsapi"},
                    ).normalize()
                )
            return items
        except httpx.HTTPError as exc:
            raise TransientCollectorError(f"NewsAPI request failed: {exc}") from exc
        finally:
            if owned:
                await client.aclose()
