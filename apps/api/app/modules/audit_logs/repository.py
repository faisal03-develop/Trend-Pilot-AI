from __future__ import annotations

import uuid

from app.modules.audit_logs.models import AuditLog
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession


class AuditRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_items(
        self, workspace_id: uuid.UUID, action: str | None, offset: int, limit: int
    ) -> tuple[list[AuditLog], int]:
        query = select(AuditLog).where(AuditLog.workspace_id == workspace_id)
        if action:
            query = query.where(AuditLog.action == action)
        total = int((await self.db.execute(select(func.count()).select_from(query.subquery()))).scalar_one())
        items = list(
            (await self.db.execute(query.order_by(AuditLog.created_at.desc()).offset(offset).limit(limit)))
            .scalars()
            .all()
        )
        return items, total
