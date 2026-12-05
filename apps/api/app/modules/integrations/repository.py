from __future__ import annotations

import uuid

from app.modules.social_accounts.models import IntegrationCredential, SocialAccount
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class IntegrationRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def social_accounts(self, workspace_id: uuid.UUID) -> list[SocialAccount]:
        return list(
            (await self.db.execute(select(SocialAccount).where(SocialAccount.workspace_id == workspace_id)))
            .scalars()
            .all()
        )

    async def credential(self, credential_id: uuid.UUID) -> IntegrationCredential | None:
        return await self.db.get(IntegrationCredential, credential_id)
