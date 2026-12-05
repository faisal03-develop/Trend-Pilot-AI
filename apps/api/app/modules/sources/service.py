from __future__ import annotations

import uuid
from datetime import UTC, datetime

from app.core.exceptions import ConflictError, NotFoundError, UnprocessableError
from app.integrations.data_sources import CollectorError, supported_collectors, validate_collector_config
from app.modules.sources.models import Source, SourceConfig
from app.modules.sources.repository import SourceRepository
from app.modules.sources.schemas import SourceCreate, SourceUpdate
from sqlalchemy.ext.asyncio import AsyncSession


class SourceService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = SourceRepository(db)

    async def list_items(self, workspace_id: uuid.UUID, source_type: str | None, enabled: bool | None) -> list[Source]:
        return await self.repo.list_items(workspace_id, source_type=source_type, enabled=enabled)

    async def get(self, workspace_id: uuid.UUID, source_id: uuid.UUID) -> Source:
        source = await self.repo.get(workspace_id, source_id)
        if source is None:
            raise NotFoundError("Source not found", code="source_not_found")
        return source

    async def create(self, workspace_id: uuid.UUID, actor_id: uuid.UUID, payload: SourceCreate) -> Source:
        try:
            validate_collector_config(str(payload.source_type), payload.config, payload.url)
        except CollectorError as exc:
            raise UnprocessableError(str(exc), code="invalid_source_config") from exc
        if await self.repo.get_by_name(workspace_id, str(payload.source_type), payload.name):
            raise ConflictError("A source with this name already exists", code="source_name_conflict")
        source = Source(
            workspace_id=workspace_id,
            source_type=str(payload.source_type),
            name=payload.name,
            description=payload.description,
            url=payload.url,
            config=payload.config,
            is_enabled=payload.is_enabled,
            status="active" if payload.is_enabled else "disabled",
            created_by_id=actor_id,
        )
        self.db.add(source)
        await self.db.flush()
        self.db.add(
            SourceConfig(
                source_id=source.id,
                workspace_id=workspace_id,
                version=1,
                config=payload.config,
                is_active=True,
                created_by_id=actor_id,
            )
        )
        await self.db.commit()
        await self.db.refresh(source)
        return source

    async def update(self, source: Source, payload: SourceUpdate) -> Source:
        data = payload.model_dump(exclude_unset=True)
        config_changed = "config" in data
        if config_changed:
            try:
                validate_collector_config(source.source_type, data["config"] or {}, data.get("url", source.url))
            except CollectorError as exc:
                raise UnprocessableError(str(exc), code="invalid_source_config") from exc
        for field, value in data.items():
            setattr(source, field, value)
        if "is_enabled" in data:
            source.status = "active" if data["is_enabled"] else "disabled"
        if config_changed:
            version = await self.repo.next_config_version(source.id)
            self.db.add(
                SourceConfig(
                    source_id=source.id,
                    workspace_id=source.workspace_id,
                    version=version,
                    config=source.config,
                    is_active=True,
                )
            )
        await self.db.commit()
        await self.db.refresh(source)
        return source

    async def delete(self, source: Source) -> None:
        await self.db.delete(source)
        await self.db.commit()

    async def logs(self, workspace_id: uuid.UUID, source_id: uuid.UUID, limit: int) -> list:
        await self.get(workspace_id, source_id)
        return await self.repo.sync_logs(workspace_id, source_id, limit)

    @staticmethod
    def supported_types() -> list[dict]:
        return supported_collectors()

    async def mark_sync(self, source: Source, *, success: bool, error: str | None = None) -> None:
        now = datetime.now(UTC)
        source.last_sync_at = now
        if success:
            source.last_success_at = now
            source.last_error = None
            source.status = "active"
        else:
            source.last_error = error
            source.status = "error"
