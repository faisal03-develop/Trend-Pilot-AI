"""Permission-gated Reddit OAuth collector (app-only OAuth)."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, ClassVar

import httpx

from app.core.config import settings
from app.integrations.data_sources.base import (
    BaseCollector,
    CollectedItem,
    IntegrationDisabledError,
    RateLimitCollectorError,
    TransientCollectorError,
)
from app.shared.utils.normalization import truncate

TOKEN_URL = "https://www.reddit.com/api/v1/access_token"
API_BASE = "https://oauth.reddit.com"


class RedditCollector(BaseCollector):
    source_type = "reddit"
    required_config: ClassVar[tuple[str, ...]] = ()

    def __init__(self, client: httpx.AsyncClient | None = None, timeout: float = 30.0) -> None:
        self._client = client
        self.timeout = timeout

    @classmethod
    def validate_config(cls, config: dict[str, Any], source_url: str | None = None) -> dict[str, Any]:
        if not (config.get("subreddits") or config.get("subreddit")):
            raise IntegrationDisabledError("Reddit sources require one or more subreddits")
        return config

    async def _token(self, client: httpx.AsyncClient) -> str:
        if not settings.reddit_enabled:
            raise IntegrationDisabledError(
                "Reddit collection is disabled. Enable REDDIT_ENABLED only after "
                "verifying Reddit API commercial-use permissions."
            )
        if not settings.reddit_client_id or not settings.reddit_client_secret:
            raise IntegrationDisabledError("Reddit OAuth credentials are not configured")
        response = await client.post(
            TOKEN_URL,
            data={"grant_type": "client_credentials"},
            auth=(settings.reddit_client_id, settings.reddit_client_secret),
            headers={"User-Agent": settings.reddit_user_agent},
        )
        if response.status_code == 429:
            raise RateLimitCollectorError("Reddit token endpoint rate limited")
        if response.status_code >= 400:
            raise TransientCollectorError(f"Reddit token request failed: {response.status_code}")
        token = response.json().get("access_token")
        if not token:
            raise TransientCollectorError("Reddit token response did not include an access token")
        return token

    async def collect(self, *, source_id: str, config: dict[str, Any], url: str | None = None) -> list[CollectedItem]:
        subreddits = config.get("subreddits") or ([config["subreddit"]] if config.get("subreddit") else [])
        if not subreddits:
            raise IntegrationDisabledError("No subreddit configured")
        sort = str(config.get("sort", "hot"))
        if sort not in {"hot", "new", "top", "rising"}:
            sort = "hot"
        limit = max(1, min(int(config.get("limit", 25)), 100))
        owned = self._client is None
        client = self._client or httpx.AsyncClient(timeout=self.timeout)
        try:
            token = await self._token(client)
            headers = {"Authorization": f"Bearer {token}", "User-Agent": settings.reddit_user_agent}
            items: list[CollectedItem] = []
            for subreddit in subreddits:
                response = await client.get(
                    f"{API_BASE}/r/{subreddit}/{sort}",
                    params={"limit": limit, "raw_json": 1},
                    headers=headers,
                )
                if response.status_code == 429:
                    retry_after = int(response.headers.get("Retry-After", "60"))
                    raise RateLimitCollectorError("Reddit rate limit reached", retry_after)
                if response.status_code in {401, 403}:
                    raise IntegrationDisabledError("Reddit API access was denied; verify app permissions")
                if response.status_code >= 500:
                    raise TransientCollectorError(f"Reddit returned {response.status_code}")
                if response.status_code >= 400:
                    raise TransientCollectorError(f"Reddit request failed: {response.status_code}")
                children = response.json().get("data", {}).get("children", [])
                for child in children:
                    post = child.get("data", {})
                    created = post.get("created_utc")
                    items.append(
                        CollectedItem(
                            external_id=str(post.get("name") or post.get("id")),
                            source_id=source_id,
                            title=post.get("title") or "(untitled)",
                            content=truncate(post.get("selftext"), 20000),
                            url=post.get("url") or f"https://www.reddit.com{post.get('permalink', '')}",
                            author=post.get("author"),
                            published_at=datetime.fromtimestamp(created, tz=UTC) if created else None,
                            engagement={
                                "score": post.get("score"),
                                "comments": post.get("num_comments"),
                                "upvote_ratio": post.get("upvote_ratio"),
                                "reddit_score": post.get("score"),
                            },
                            metadata={
                                "subreddit": post.get("subreddit"),
                                "permalink": post.get("permalink"),
                                "is_self": post.get("is_self"),
                            },
                        ).normalize()
                    )
            return items
        except httpx.HTTPError as exc:
            raise TransientCollectorError(f"Reddit request failed: {exc}") from exc
        finally:
            if owned:
                await client.aclose()
