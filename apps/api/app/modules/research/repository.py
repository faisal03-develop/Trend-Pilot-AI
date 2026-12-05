from __future__ import annotations

import uuid

from app.modules.research.models import ResearchFinding, ResearchReport, ResearchSource
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class ResearchRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_items(
        self, workspace_id: uuid.UUID, trend_id: uuid.UUID | None, offset: int, limit: int
    ) -> tuple[list[ResearchReport], int]:
        from sqlalchemy import func

        query = select(ResearchReport).where(ResearchReport.workspace_id == workspace_id)
        if trend_id:
            query = query.where(ResearchReport.trend_id == trend_id)
        total = int((await self.db.execute(select(func.count()).select_from(query.subquery()))).scalar_one())
        reports = list(
            (await self.db.execute(query.order_by(ResearchReport.created_at.desc()).offset(offset).limit(limit)))
            .scalars()
            .all()
        )
        return reports, total

    async def get(self, workspace_id: uuid.UUID, report_id: uuid.UUID) -> ResearchReport | None:
        return (
            await self.db.execute(
                select(ResearchReport).where(
                    ResearchReport.id == report_id, ResearchReport.workspace_id == workspace_id
                )
            )
        ).scalar_one_or_none()

    async def latest_for_trend(self, workspace_id: uuid.UUID, trend_id: uuid.UUID) -> ResearchReport | None:
        return (
            (
                await self.db.execute(
                    select(ResearchReport)
                    .where(ResearchReport.workspace_id == workspace_id, ResearchReport.trend_id == trend_id)
                    .order_by(ResearchReport.version.desc(), ResearchReport.created_at.desc())
                )
            )
            .scalars()
            .first()
        )

    async def sources(self, report_id: uuid.UUID) -> list[ResearchSource]:
        return list(
            (
                await self.db.execute(
                    select(ResearchSource)
                    .where(ResearchSource.report_id == report_id)
                    .order_by(ResearchSource.credibility.desc())
                )
            )
            .scalars()
            .all()
        )

    async def findings(self, report_id: uuid.UUID) -> list[ResearchFinding]:
        return list(
            (await self.db.execute(select(ResearchFinding).where(ResearchFinding.report_id == report_id)))
            .scalars()
            .all()
        )

    async def next_version(self, workspace_id: uuid.UUID, trend_id: uuid.UUID) -> int:
        from sqlalchemy import func

        value = (
            await self.db.execute(
                select(func.count(ResearchReport.id)).where(
                    ResearchReport.workspace_id == workspace_id, ResearchReport.trend_id == trend_id
                )
            )
        ).scalar_one()
        return int(value) + 1
