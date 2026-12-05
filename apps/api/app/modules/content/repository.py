from __future__ import annotations

import uuid

from app.modules.content.models import (
    ContentIdea,
    ContentPost,
    ContentSource,
    ContentTag,
    ContentVersion,
)
from sqlalchemy import Select, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession


class ContentRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    def _base(self, workspace_id: uuid.UUID) -> Select:
        return select(ContentPost).where(ContentPost.workspace_id == workspace_id)

    async def list_items(
        self,
        workspace_id: uuid.UUID,
        *,
        status: str | None,
        format_: str | None,
        trend_id: uuid.UUID | None,
        search: str | None,
        offset: int,
        limit: int,
    ) -> tuple[list[ContentPost], int]:
        query = self._base(workspace_id)
        if status:
            query = query.where(ContentPost.status == status)
        if format_:
            query = query.where(ContentPost.format == format_)
        if trend_id:
            query = query.where(ContentPost.trend_id == trend_id)
        if search:
            pattern = f"%{search}%"
            query = query.where(or_(ContentPost.title.ilike(pattern), ContentPost.body.ilike(pattern)))
        total = int((await self.db.execute(select(func.count()).select_from(query.subquery()))).scalar_one())
        posts: list[ContentPost] = list(
            (await self.db.execute(query.order_by(ContentPost.updated_at.desc()).offset(offset).limit(limit)))
            .scalars()
            .all()
        )
        return posts, total

    async def get(self, workspace_id: uuid.UUID, content_id: uuid.UUID) -> ContentPost | None:
        return (
            await self.db.execute(
                select(ContentPost).where(ContentPost.id == content_id, ContentPost.workspace_id == workspace_id)
            )
        ).scalar_one_or_none()

    async def next_version(self, content_id: uuid.UUID) -> int:
        latest = (
            await self.db.execute(
                select(func.max(ContentVersion.version)).where(ContentVersion.content_post_id == content_id)
            )
        ).scalar_one()
        return int(latest or 0) + 1

    async def versions(self, content_id: uuid.UUID) -> list[ContentVersion]:
        return list(
            (
                await self.db.execute(
                    select(ContentVersion)
                    .where(ContentVersion.content_post_id == content_id)
                    .order_by(ContentVersion.version.desc())
                )
            )
            .scalars()
            .all()
        )

    async def get_version(self, content_id: uuid.UUID, version_id: uuid.UUID) -> ContentVersion | None:
        return (
            await self.db.execute(
                select(ContentVersion).where(
                    ContentVersion.id == version_id, ContentVersion.content_post_id == content_id
                )
            )
        ).scalar_one_or_none()

    async def list_ideas(self, workspace_id: uuid.UUID, offset: int, limit: int) -> tuple[list[ContentIdea], int]:
        query = select(ContentIdea).where(ContentIdea.workspace_id == workspace_id)
        total = int((await self.db.execute(select(func.count()).select_from(query.subquery()))).scalar_one())
        items = list(
            (await self.db.execute(query.order_by(ContentIdea.created_at.desc()).offset(offset).limit(limit)))
            .scalars()
            .all()
        )
        return items, total

    async def get_idea(self, workspace_id: uuid.UUID, idea_id: uuid.UUID) -> ContentIdea | None:
        return (
            await self.db.execute(
                select(ContentIdea).where(ContentIdea.id == idea_id, ContentIdea.workspace_id == workspace_id)
            )
        ).scalar_one_or_none()

    async def sources(self, content_id: uuid.UUID) -> list[ContentSource]:
        return list(
            (await self.db.execute(select(ContentSource).where(ContentSource.content_post_id == content_id)))
            .scalars()
            .all()
        )

    async def tags(self, content_id: uuid.UUID) -> list[ContentTag]:
        return list(
            (await self.db.execute(select(ContentTag).where(ContentTag.content_post_id == content_id))).scalars().all()
        )
