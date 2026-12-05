from __future__ import annotations

import uuid

from app.modules.sources.models import IntegrationSyncLog, Source, SourceConfig
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class SourceRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_items(
        self, workspace_id: uuid.UUID, *, source_type: str | None = None, enabled: bool | None = None
    ) -> list[Source]:
        query = select(Source).where(Source.workspace_id == workspace_id).order_by(Source.created_at.desc())
        if source_type:
            query = query.where(Source.source_type == source_type)
        if enabled is not None:
            query = query.where(Source.is_enabled.is_(enabled))
        return list((await self.db.execute(query)).scalars().all())

    async def get(self, workspace_id: uuid.UUID, source_id: uuid.UUID) -> Source | None:
        return (
            await self.db.execute(select(Source).where(Source.id == source_id, Source.workspace_id == workspace_id))
        ).scalar_one_or_none()

    async def get_by_name(self, workspace_id: uuid.UUID, source_type: str, name: str) -> Source | None:
        return (
            await self.db.execute(
                select(Source).where(
                    Source.workspace_id == workspace_id,
                    Source.source_type == source_type,
                    Source.name == name,
                )
            )
        ).scalar_one_or_none()

    async def latest_config(self, source_id: uuid.UUID) -> SourceConfig | None:
        return (
            (
                await self.db.execute(
                    select(SourceConfig)
                    .where(SourceConfig.source_id == source_id, SourceConfig.is_active.is_(True))
                    .order_by(SourceConfig.version.desc())
                )
            )
            .scalars()
            .first()
        )

    async def next_config_version(self, source_id: uuid.UUID) -> int:
        current = await self.latest_config(source_id)
        return (current.version + 1) if current else 1

    async def sync_logs(
        self, workspace_id: uuid.UUID, source_id: uuid.UUID, limit: int = 50
    ) -> list[IntegrationSyncLog]:
        return list(
            (
                await self.db.execute(
                    select(IntegrationSyncLog)
                    .where(
                        IntegrationSyncLog.workspace_id == workspace_id,
                        IntegrationSyncLog.source_id == source_id,
                    )
                    .order_by(IntegrationSyncLog.created_at.desc())
                    .limit(limit)
                )
            )
            .scalars()
            .all()
        )
