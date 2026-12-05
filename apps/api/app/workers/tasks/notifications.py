from __future__ import annotations

import uuid

from app.workers.base import run_async, with_session
from app.workers.celery_app import celery_app


@celery_app.task(name="notifications.send_email")
def send_notification_email_task(notification_id: str) -> dict:
    async def handler(session):
        from app.modules.notifications.email import send_email
        from app.modules.notifications.models import Notification
        from app.modules.users.models import User

        notification = await session.get(Notification, uuid.UUID(notification_id))
        if notification is None:
            return {"sent": False, "reason": "notification_not_found"}
        user = await session.get(User, notification.user_id)
        if user is None or not user.email:
            return {"sent": False, "reason": "user_not_found"}
        await send_email(
            to=user.email,
            subject=notification.title,
            text=notification.body or notification.title,
            html=None,
        )
        return {"sent": True}

    return run_async(lambda: with_session(handler))
