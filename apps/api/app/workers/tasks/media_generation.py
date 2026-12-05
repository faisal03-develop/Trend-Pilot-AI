from __future__ import annotations

import uuid

from app.workers.base import run_async, with_session
from app.workers.celery_app import celery_app


@celery_app.task(name="media.generate_carousel")
def generate_carousel_task(workspace_id: str, user_id: str, payload: dict) -> dict:
    async def handler(session):
        from app.modules.media.schemas import CarouselGenerateRequest
        from app.modules.media.service import MediaService

        document = await MediaService(session).generate_carousel(
            uuid.UUID(workspace_id),
            uuid.UUID(user_id),
            CarouselGenerateRequest.model_validate(payload),
        )
        return {"carousel_id": str(document.id), "pdf_url": document.pdf_url}

    return run_async(lambda: with_session(handler))
