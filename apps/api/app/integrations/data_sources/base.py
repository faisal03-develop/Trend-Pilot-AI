"""Common collector contract and normalized collected item."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any, ClassVar

from app.shared.utils.normalization import (
    content_hash,
    normalize_text,
    normalize_url,
    truncate,
)


class CollectorError(Exception):
    retryable = False
    error_type = "collector_error"


class TransientCollectorError(CollectorError):
    retryable = True
    error_type = "transient_error"


class RateLimitCollectorError(CollectorError):
    retryable = True
    error_type = "rate_limited"

    def __init__(self, message: str, retry_after_seconds: int = 60) -> None:
        super().__init__(message)
        self.retry_after_seconds = retry_after_seconds


class IntegrationDisabledError(CollectorError):
    error_type = "integration_disabled"


@dataclass(slots=True)
class CollectedItem:
    external_id: str
    source_id: str
    title: str
    content: str | None = None
    url: str | None = None
    author: str | None = None
    published_at: datetime | None = None
    collected_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    engagement: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)
    summary: str | None = None

    def normalize(self) -> CollectedItem:
        self.external_id = str(self.external_id).strip()
        self.title = normalize_text(self.title)[:1024]
        self.content = normalize_text(self.content or "") or None
        self.summary = truncate(normalize_text(self.summary or "") or None, 4000)
        self.url = normalize_url(self.url) if self.url else None
        if self.published_at is not None:
            self.published_at = (
                self.published_at.replace(tzinfo=UTC)
                if self.published_at.tzinfo is None
                else self.published_at.astimezone(UTC)
            )
        return self

    @property
    def content_hash(self) -> str:
        return content_hash(self.title, self.content or self.summary)

    @property
    def dedup_key(self) -> str:
        return content_hash(self.url) if self.url else self.content_hash

    def as_dict(self) -> dict[str, Any]:
        return {
            "external_id": self.external_id,
            "source_id": self.source_id,
            "title": self.title,
            "content": self.content,
            "url": self.url,
            "author": self.author,
            "published_at": self.published_at.isoformat() if self.published_at else None,
            "collected_at": self.collected_at.isoformat(),
            "engagement": self.engagement,
            "metadata": self.metadata,
        }


class BaseCollector(ABC):
    source_type: ClassVar[str]
    required_config: ClassVar[tuple[str, ...]] = ()
    supports_manual_collection: ClassVar[bool] = True

    @classmethod
    def validate_config(cls, config: dict[str, Any], source_url: str | None = None) -> dict[str, Any]:
        missing = [key for key in cls.required_config if not config.get(key) and not source_url]
        if missing:
            raise CollectorError(f"Missing required configuration: {', '.join(missing)}")
        return config

    @abstractmethod
    async def collect(
        self, *, source_id: str, config: dict[str, Any], url: str | None = None
    ) -> list[CollectedItem]: ...

    @classmethod
    def describe(cls) -> dict[str, Any]:
        return {
            "source_type": cls.source_type,
            "required_config": list(cls.required_config),
            "supports_manual_collection": cls.supports_manual_collection,
        }
