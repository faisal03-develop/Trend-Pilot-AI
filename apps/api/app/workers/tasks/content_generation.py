from __future__ import annotations

import uuid

from app.workers.base import run_async, with_session
from app.workers.celery_app import celery_app


@celery_app.task(name="content.generate")
def generate_content_task(workspace_id: str, user_id: str, payload: dict) -> dict:
    async def handler(session):
        from app.modules.content.schemas import ContentGenerateRequest
        from app.modules.content.service import ContentService

        post = await ContentService(session).generate(
            uuid.UUID(workspace_id),
            uuid.UUID(user_id),
            ContentGenerateRequest.model_validate(payload),
        )
        return {"content_id": str(post.id), "status": post.status}

    return run_async(lambda: with_session(handler))
