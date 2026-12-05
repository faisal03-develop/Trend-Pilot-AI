from __future__ import annotations

import uuid

from app.core.config import settings
from app.integrations.data_sources import supported_collectors
from app.integrations.social import platform_statuses
from app.integrations.storage import storage_status
from app.modules.ai.provider import ai_status
from app.modules.social_accounts.repository import SocialAccountRepository
from sqlalchemy.ext.asyncio import AsyncSession


class IntegrationService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def status(self, workspace_id: uuid.UUID) -> dict:
        accounts = await SocialAccountRepository(self.db).list_items(workspace_id)
        connected_counts: dict[str, int] = {}
        for account in accounts:
            if account.status == "connected":
                connected_counts[account.platform] = connected_counts.get(account.platform, 0) + 1
        return {
            "ai": ai_status(),
            "storage": storage_status(),
            "email": {
                "provider": settings.email_provider,
                "configured": settings.email_provider == "console"
                or bool(settings.smtp_host and settings.smtp_username),
            },
            "platforms": [
                {**status, "connected_accounts": connected_counts.get(status["platform"], 0)}
                for status in platform_statuses()
            ],
            "data_sources": supported_collectors(),
        }
