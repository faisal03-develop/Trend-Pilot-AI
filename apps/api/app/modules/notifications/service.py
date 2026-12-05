from __future__ import annotations

import uuid
from datetime import UTC, datetime

from app.core.exceptions import NotFoundError
from app.core.logging import get_logger
from app.modules.notifications.models import Notification, NotificationPreference
from app.modules.notifications.repository import NotificationRepository
from app.modules.workspaces.models import WorkspaceMember
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

logger = get_logger(__name__)


class NotificationService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = NotificationRepository(db)

    async def notify(
        self,
        *,
        workspace_id: uuid.UUID,
        user_id: uuid.UUID,
        type_: str,
        title: str,
        body: str | None = None,
        link: str | None = None,
        data: dict | None = None,
        send_email: bool = True,
    ) -> Notification | None:
        preference = await self.repo.get_preference(workspace_id, user_id, type_)
        if preference is not None and not preference.in_app:
            return None
        notification = Notification(
            workspace_id=workspace_id,
            user_id=user_id,
            type=type_,
            title=title,
            body=body,
            link=link,
            data=data or {},
        )
        self.db.add(notification)
        await self.db.flush()
        if send_email and (preference is None or preference.email):
            self._enqueue_email(notification.id)
        return notification

    async def notify_roles(
        self,
        *,
        workspace_id: uuid.UUID,
        roles: list[str],
        type_: str,
        title: str,
        body: str | None = None,
        link: str | None = None,
        data: dict | None = None,
        exclude_user_id: uuid.UUID | None = None,
    ) -> list[Notification]:
        rows = await self.db.execute(
            select(WorkspaceMember.user_id).where(
                WorkspaceMember.workspace_id == workspace_id,
                WorkspaceMember.role.in_(roles),
                WorkspaceMember.is_active.is_(True),
            )
        )
        created: list[Notification] = []
        for (user_id,) in rows.all():
            if exclude_user_id and user_id == exclude_user_id:
                continue
            item = await self.notify(
                workspace_id=workspace_id,
                user_id=user_id,
                type_=type_,
                title=title,
                body=body,
                link=link,
                data=data,
            )
            if item:
                created.append(item)
        return created

    def _enqueue_email(self, notification_id: uuid.UUID) -> None:
        try:
            from app.workers.tasks.notifications import send_notification_email_task

            send_notification_email_task.delay(str(notification_id))
        except Exception as exc:
            logger.info(
                "notification_email_enqueue_skipped",
                extra={"event": "notification_email_enqueue_skipped"},
                exc_info=exc,
            )

    async def list_items(
        self, workspace_id: uuid.UUID, user_id: uuid.UUID, *, unread_only: bool, page: int, page_size: int
    ) -> tuple[list[Notification], int]:
        return await self.repo.list_items(
            workspace_id, user_id, unread_only=unread_only, offset=(page - 1) * page_size, limit=page_size
        )

    async def mark_read(self, workspace_id: uuid.UUID, user_id: uuid.UUID, notification_id: uuid.UUID) -> Notification:
        notification = await self.repo.get(workspace_id, user_id, notification_id)
        if notification is None:
            raise NotFoundError("Notification not found", code="notification_not_found")
        notification.is_read = True
        notification.read_at = datetime.now(UTC)
        await self.db.commit()
        await self.db.refresh(notification)
        return notification

    async def mark_all_read(self, workspace_id: uuid.UUID, user_id: uuid.UUID) -> int:
        items, _ = await self.repo.list_items(workspace_id, user_id, unread_only=True, offset=0, limit=1000)
        now = datetime.now(UTC)
        for item in items:
            item.is_read = True
            item.read_at = now
        await self.db.commit()
        return len(items)

    async def unread_count(self, workspace_id: uuid.UUID, user_id: uuid.UUID) -> int:
        return await self.repo.unread_count(workspace_id, user_id)

    async def preferences(self, workspace_id: uuid.UUID, user_id: uuid.UUID) -> list[NotificationPreference]:
        return await self.repo.preferences(workspace_id, user_id)

    async def update_preferences(
        self, workspace_id: uuid.UUID, user_id: uuid.UUID, entries: list[dict]
    ) -> list[NotificationPreference]:
        for entry in entries:
            type_ = str(entry.get("notification_type") or entry.get("type") or "")
            if not type_:
                continue
            preference = await self.repo.get_preference(workspace_id, user_id, type_)
            if preference is None:
                preference = NotificationPreference(workspace_id=workspace_id, user_id=user_id, notification_type=type_)
                self.db.add(preference)
            preference.in_app = bool(entry.get("in_app", True))
            preference.email = bool(entry.get("email", True))
        await self.db.commit()
        return await self.repo.preferences(workspace_id, user_id)
