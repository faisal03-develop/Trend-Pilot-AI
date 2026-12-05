from __future__ import annotations

import uuid

from app.core.exceptions import ConflictError, NotFoundError
from app.modules.content.models import ContentTemplate
from app.modules.content_templates.repository import ContentTemplateRepository
from app.modules.content_templates.schemas import ContentTemplateCreate
from sqlalchemy.ext.asyncio import AsyncSession


class ContentTemplateService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = ContentTemplateRepository(db)

    async def list_items(self, workspace_id: uuid.UUID) -> list[ContentTemplate]:
        return await self.repo.list_items(workspace_id)

    async def create(self, workspace_id: uuid.UUID, payload: ContentTemplateCreate) -> ContentTemplate:
        existing = await self.repo.list_items(workspace_id)
        if any(item.name == payload.name and item.workspace_id == workspace_id for item in existing):
            raise ConflictError("A template with this name already exists", code="template_exists")
        template = ContentTemplate(
            workspace_id=workspace_id,
            name=payload.name,
            format=payload.format,
            description=payload.description,
            structure=payload.structure,
            is_system=False,
        )
        self.db.add(template)
        await self.db.commit()
        await self.db.refresh(template)
        return template

    async def delete(self, workspace_id: uuid.UUID, template_id: uuid.UUID) -> None:
        template = await self.repo.get(workspace_id, template_id)
        if template is None:
            raise NotFoundError("Template not found", code="template_not_found")
        if template.is_system or template.workspace_id is None:
            raise ConflictError("System templates cannot be deleted", code="system_template")
        await self.db.delete(template)
        await self.db.commit()
