from __future__ import annotations

import uuid

from app.modules.notifications.models import Notification, NotificationPreference
from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession


class NotificationRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    def _base(self, workspace_id: uuid.UUID, user_id: uuid.UUID) -> Select:
        return select(Notification).where(Notification.workspace_id == workspace_id, Notification.user_id == user_id)

    async def list_items(
        self, workspace_id: uuid.UUID, user_id: uuid.UUID, *, unread_only: bool, offset: int, limit: int
    ) -> tuple[list[Notification], int]:
        query = self._base(workspace_id, user_id)
        if unread_only:
            query = query.where(Notification.is_read.is_(False))
        total = int((await self.db.execute(select(func.count()).select_from(query.subquery()))).scalar_one())
        items: list[Notification] = list(
            (await self.db.execute(query.order_by(Notification.created_at.desc()).offset(offset).limit(limit)))
            .scalars()
            .all()
        )
        return items, total

    async def get(self, workspace_id: uuid.UUID, user_id: uuid.UUID, notification_id: uuid.UUID) -> Notification | None:
        return (
            await self.db.execute(
                select(Notification).where(
                    Notification.id == notification_id,
                    Notification.workspace_id == workspace_id,
                    Notification.user_id == user_id,
                )
            )
        ).scalar_one_or_none()

    async def unread_count(self, workspace_id: uuid.UUID, user_id: uuid.UUID) -> int:
        return int(
            (
                await self.db.execute(
                    select(func.count(Notification.id)).where(
                        Notification.workspace_id == workspace_id,
                        Notification.user_id == user_id,
                        Notification.is_read.is_(False),
                    )
                )
            ).scalar_one()
        )

    async def preferences(self, workspace_id: uuid.UUID, user_id: uuid.UUID) -> list[NotificationPreference]:
        return list(
            (
                await self.db.execute(
                    select(NotificationPreference).where(
                        NotificationPreference.workspace_id == workspace_id,
                        NotificationPreference.user_id == user_id,
                    )
                )
            )
            .scalars()
            .all()
        )

    async def get_preference(
        self, workspace_id: uuid.UUID, user_id: uuid.UUID, type_: str
    ) -> NotificationPreference | None:
        return (
            await self.db.execute(
                select(NotificationPreference).where(
                    NotificationPreference.workspace_id == workspace_id,
                    NotificationPreference.user_id == user_id,
                    NotificationPreference.notification_type == type_,
                )
            )
        ).scalar_one_or_none()
