"""Official Hacker News Firebase API collector."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from typing import Any

import httpx

from app.integrations.data_sources.base import (
    BaseCollector,
    CollectedItem,
    RateLimitCollectorError,
    TransientCollectorError,
)
from app.shared.utils.normalization import truncate

BASE_URL = "https://hacker-news.firebaseio.com/v0"


class HackerNewsCollector(BaseCollector):
    source_type = "hackernews"

    def __init__(self, client: httpx.AsyncClient | None = None, timeout: float = 20.0) -> None:
        self._client = client
        self.timeout = timeout

    async def collect(self, *, source_id: str, config: dict[str, Any], url: str | None = None) -> list[CollectedItem]:
        story_type = str(config.get("story_type", "top")).lower()
        if story_type not in {"top", "new", "best"}:
            story_type = "top"
        limit = max(1, min(int(config.get("limit", 30)), 100))
        include_comments = bool(config.get("include_comments", False))
        max_comments = max(0, min(int(config.get("max_comments", 5)), 20))
        owned = self._client is None
        client = self._client or httpx.AsyncClient(timeout=self.timeout, headers={"User-Agent": "trendpilot-ai/0.1"})
        try:
            response = await client.get(f"{BASE_URL}/{story_type}stories.json")
            self._raise_for_status(response)
            ids = (response.json() or [])[:limit]
            semaphore = asyncio.Semaphore(8)

            async def fetch_story(story_id: int) -> CollectedItem | None:
                async with semaphore:
                    item_response = await client.get(f"{BASE_URL}/item/{story_id}.json")
                if item_response.status_code != 200:
                    return None
                item = item_response.json()
                if not item or item.get("deleted") or item.get("dead"):
                    return None
                comments: list[dict[str, Any]] = []
                if include_comments and max_comments:
                    comment_ids = (item.get("kids") or [])[:max_comments]
                    for comment_id in comment_ids:
                        async with semaphore:
                            cr = await client.get(f"{BASE_URL}/item/{comment_id}.json")
                        if cr.status_code == 200 and cr.json():
                            comment = cr.json()
                            if not comment.get("deleted") and not comment.get("dead"):
                                comments.append(
                                    {
                                        "id": str(comment.get("id")),
                                        "author": comment.get("by"),
                                        "text": truncate(comment.get("text"), 2000),
                                        "time": comment.get("time"),
                                    }
                                )
                published = datetime.fromtimestamp(item.get("time", 0), tz=UTC) if item.get("time") else None
                hn_url = f"https://news.ycombinator.com/item?id={story_id}"
                return CollectedItem(
                    external_id=str(story_id),
                    source_id=source_id,
                    title=item.get("title") or "(untitled)",
                    content=item.get("text") or None,
                    url=item.get("url") or hn_url,
                    author=item.get("by"),
                    published_at=published,
                    engagement={
                        "score": item.get("score"),
                        "comments": item.get("descendants"),
                        "hn_score": item.get("score"),
                        "hn_comments": item.get("descendants"),
                    },
                    metadata={
                        "story_type": story_type,
                        "hn_url": hn_url,
                        "type": item.get("type"),
                        "comments_sample": comments,
                    },
                )

            items = await asyncio.gather(*(fetch_story(story_id) for story_id in ids))
            return [item.normalize() for item in items if item is not None]
        except httpx.HTTPError as exc:
            raise TransientCollectorError(f"Hacker News request failed: {exc}") from exc
        finally:
            if owned:
                await client.aclose()

    @staticmethod
    def _raise_for_status(response: httpx.Response) -> None:
        if response.status_code == 429:
            retry_after = int(response.headers.get("Retry-After", "60"))
            raise RateLimitCollectorError("Hacker News rate limit reached", retry_after)
        if response.status_code >= 500:
            raise TransientCollectorError(f"Hacker News returned {response.status_code}")
        if response.status_code >= 400:
            raise TransientCollectorError(f"Hacker News returned {response.status_code}")
