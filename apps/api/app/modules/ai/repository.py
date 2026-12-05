from __future__ import annotations

import uuid
from datetime import datetime

from app.modules.ai.models import AIGenerationJob, AIUsageLog
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession


class AIRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def usage_summary(self, workspace_id: uuid.UUID, since: datetime | None = None) -> dict:
        query = select(
            func.count(AIUsageLog.id),
            func.coalesce(func.sum(AIUsageLog.total_tokens), 0),
            func.coalesce(func.sum(AIUsageLog.estimated_cost), 0.0),
        ).where(AIUsageLog.workspace_id == workspace_id)
        if since:
            query = query.where(AIUsageLog.created_at >= since)
        total_requests, total_tokens, cost = (await self.db.execute(query)).one()
        by_type_rows = await self.db.execute(
            select(AIUsageLog.request_type, func.count(AIUsageLog.id))
            .where(AIUsageLog.workspace_id == workspace_id)
            .group_by(AIUsageLog.request_type)
        )
        return {
            "total_requests": int(total_requests),
            "total_tokens": int(total_tokens),
            "estimated_cost": float(cost),
            "by_request_type": {row[0]: int(row[1]) for row in by_type_rows.all()},
        }

    async def list_usage(self, workspace_id: uuid.UUID, limit: int = 100) -> list[AIUsageLog]:
        return list(
            (
                await self.db.execute(
                    select(AIUsageLog)
                    .where(AIUsageLog.workspace_id == workspace_id)
                    .order_by(AIUsageLog.created_at.desc())
                    .limit(limit)
                )
            )
            .scalars()
            .all()
        )

    async def list_jobs(self, workspace_id: uuid.UUID, limit: int = 50) -> list[AIGenerationJob]:
        return list(
            (
                await self.db.execute(
                    select(AIGenerationJob)
                    .where(AIGenerationJob.workspace_id == workspace_id)
                    .order_by(AIGenerationJob.created_at.desc())
                    .limit(limit)
                )
            )
            .scalars()
            .all()
        )

    async def get_job(self, workspace_id: uuid.UUID, job_id: uuid.UUID) -> AIGenerationJob | None:
        return (
            await self.db.execute(
                select(AIGenerationJob).where(
                    AIGenerationJob.id == job_id, AIGenerationJob.workspace_id == workspace_id
                )
            )
        ).scalar_one_or_none()
