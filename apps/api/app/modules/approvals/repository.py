from __future__ import annotations

import uuid

from app.modules.approvals.models import Approval, ApprovalComment, ApprovalHistory
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession


class ApprovalRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_items(
        self, workspace_id: uuid.UUID, status: str | None, offset: int, limit: int
    ) -> tuple[list[Approval], int]:
        query = select(Approval).where(Approval.workspace_id == workspace_id)
        if status:
            query = query.where(Approval.status == status)
        total = int((await self.db.execute(select(func.count()).select_from(query.subquery()))).scalar_one())
        items = list(
            (await self.db.execute(query.order_by(Approval.created_at.desc()).offset(offset).limit(limit)))
            .scalars()
            .all()
        )
        return items, total

    async def get(self, workspace_id: uuid.UUID, approval_id: uuid.UUID) -> Approval | None:
        return (
            await self.db.execute(
                select(Approval).where(Approval.id == approval_id, Approval.workspace_id == workspace_id)
            )
        ).scalar_one_or_none()

    async def pending_for_content(self, content_id: uuid.UUID) -> list[Approval]:
        return list(
            (
                await self.db.execute(
                    select(Approval).where(
                        Approval.content_post_id == content_id,
                        Approval.status == "pending",
                    )
                )
            )
            .scalars()
            .all()
        )

    async def active_for_content(self, content_id: uuid.UUID) -> list[Approval]:
        return list(
            (
                await self.db.execute(
                    select(Approval).where(
                        Approval.content_post_id == content_id,
                        Approval.status.in_(["pending", "approved"]),
                    )
                )
            )
            .scalars()
            .all()
        )

    async def latest_for_content(self, content_id: uuid.UUID) -> Approval | None:
        return (
            (
                await self.db.execute(
                    select(Approval).where(Approval.content_post_id == content_id).order_by(Approval.created_at.desc())
                )
            )
            .scalars()
            .first()
        )

    async def history(self, approval_id: uuid.UUID) -> list[ApprovalHistory]:
        return list(
            (
                await self.db.execute(
                    select(ApprovalHistory)
                    .where(ApprovalHistory.approval_id == approval_id)
                    .order_by(ApprovalHistory.created_at.asc())
                )
            )
            .scalars()
            .all()
        )

    async def comments(self, approval_id: uuid.UUID) -> list[ApprovalComment]:
        return list(
            (
                await self.db.execute(
                    select(ApprovalComment)
                    .where(ApprovalComment.approval_id == approval_id)
                    .order_by(ApprovalComment.created_at.asc())
                )
            )
            .scalars()
            .all()
        )

    async def approved_for_version(self, content_id: uuid.UUID, version_id: uuid.UUID) -> Approval | None:
        return (
            (
                await self.db.execute(
                    select(Approval).where(
                        Approval.content_post_id == content_id,
                        Approval.content_version_id == version_id,
                        Approval.status == "approved",
                        Approval.invalidated_at.is_(None),
                    )
                )
            )
            .scalars()
            .first()
        )
