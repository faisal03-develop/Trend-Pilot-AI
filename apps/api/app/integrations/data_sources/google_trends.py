"""Google Trends adapter placeholder.

Google does not currently offer a generally available, documented Trends API for
arbitrary third-party use. This adapter intentionally reports a disabled state
rather than depending on undocumented endpoints or scraping.
"""

from __future__ import annotations

from typing import Any

from app.core.config import settings
from app.integrations.data_sources.base import (
    BaseCollector,
    CollectedItem,
    IntegrationDisabledError,
)


class GoogleTrendsCollector(BaseCollector):
    source_type = "google_trends"
    supports_manual_collection = False

    @classmethod
    def describe(cls) -> dict[str, Any]:
        return {
            "source_type": cls.source_type,
            "enabled": settings.google_trends_enabled,
            "supports_manual_collection": False,
            "notes": (
                "Disabled: no generally available official Google Trends API. "
                "Provide approved API access before enabling this provider."
            ),
        }

    async def collect(self, *, source_id: str, config: dict[str, Any], url: str | None = None) -> list[CollectedItem]:
        raise IntegrationDisabledError(
            "Google Trends has no supported public API for this use case. "
            "Configure an approved data provider before enabling collection."
        )
