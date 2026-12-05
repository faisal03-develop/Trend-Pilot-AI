from __future__ import annotations

import uuid

from app.modules.social_accounts.models import IntegrationCredential, SocialAccount
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

ACCESS_TOKEN = "oauth_access_token"
REFRESH_TOKEN = "oauth_refresh_token"


class SocialAccountRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_items(self, workspace_id: uuid.UUID, platform: str | None = None) -> list[SocialAccount]:
        query = select(SocialAccount).where(SocialAccount.workspace_id == workspace_id)
        if platform:
            query = query.where(SocialAccount.platform == platform)
        return list((await self.db.execute(query.order_by(SocialAccount.created_at.desc()))).scalars().all())

    async def get(self, workspace_id: uuid.UUID, account_id: uuid.UUID) -> SocialAccount | None:
        return (
            await self.db.execute(
                select(SocialAccount).where(SocialAccount.id == account_id, SocialAccount.workspace_id == workspace_id)
            )
        ).scalar_one_or_none()

    async def get_by_external(
        self, workspace_id: uuid.UUID, platform: str, external_account_id: str
    ) -> SocialAccount | None:
        return (
            await self.db.execute(
                select(SocialAccount).where(
                    SocialAccount.workspace_id == workspace_id,
                    SocialAccount.platform == platform,
                    SocialAccount.external_account_id == external_account_id,
                )
            )
        ).scalar_one_or_none()

    async def credential(
        self, workspace_id: uuid.UUID, account_id: uuid.UUID | None, credential_type: str, key: str = "default"
    ) -> IntegrationCredential | None:
        query = select(IntegrationCredential).where(
            IntegrationCredential.workspace_id == workspace_id,
            IntegrationCredential.credential_type == credential_type,
        )
        if account_id is None:
            # Workspace-level credentials are uniquely identified by key.
            query = query.where(
                IntegrationCredential.social_account_id.is_(None),
                IntegrationCredential.credential_key == key,
            )
        else:
            # Account-scoped credentials are identified by the account. The
            # key is intentionally ignored so older rows stored under
            # "default" remain readable after the per-account key change.
            query = query.where(IntegrationCredential.social_account_id == account_id)
        query = query.order_by(IntegrationCredential.created_at.desc())
        return (await self.db.execute(query)).scalars().first()

    async def credentials_for_account(self, account_id: uuid.UUID) -> list[IntegrationCredential]:
        return list(
            (
                await self.db.execute(
                    select(IntegrationCredential).where(IntegrationCredential.social_account_id == account_id)
                )
            )
            .scalars()
            .all()
        )
