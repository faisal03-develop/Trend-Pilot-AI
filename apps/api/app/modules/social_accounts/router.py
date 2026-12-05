from __future__ import annotations

import uuid

from app.api.dependencies.workspace import WorkspaceContext, require_permission
from app.core.permissions import Permission
from app.modules.social_accounts.schemas import AuthorizeResponse, SocialAccountRead
from app.modules.social_accounts.service import SocialAccountService
from app.shared.schemas.common import MessageResponse
from fastapi import APIRouter, Depends, Query

router = APIRouter(prefix="/social-accounts", tags=["Social Accounts"])


@router.get("", response_model=list[SocialAccountRead])
async def list_accounts(
    ctx: WorkspaceContext = Depends(require_permission(Permission.INTEGRATION_VIEW)),
    platform: str | None = Query(default=None),
) -> list[SocialAccountRead]:
    accounts = await SocialAccountService(ctx.db).list_items(ctx.workspace_id, platform)
    return [SocialAccountRead.model_validate(item) for item in accounts]


@router.get("/{account_id}", response_model=SocialAccountRead)
async def get_account(
    account_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.INTEGRATION_VIEW)),
) -> SocialAccountRead:
    return SocialAccountRead.model_validate(await SocialAccountService(ctx.db).get(ctx.workspace_id, account_id))


@router.post("/linkedin/authorize", response_model=AuthorizeResponse)
async def linkedin_authorize(
    ctx: WorkspaceContext = Depends(require_permission(Permission.INTEGRATION_MANAGE)),
) -> AuthorizeResponse:
    url, state = await SocialAccountService(ctx.db).authorize_url(ctx.workspace_id, ctx.user.id, "linkedin")
    return AuthorizeResponse(authorization_url=url, state=state, expires_in=900)


@router.post("/instagram/authorize", response_model=AuthorizeResponse)
async def instagram_authorize(
    ctx: WorkspaceContext = Depends(require_permission(Permission.INTEGRATION_MANAGE)),
) -> AuthorizeResponse:
    url, state = await SocialAccountService(ctx.db).authorize_url(ctx.workspace_id, ctx.user.id, "instagram")
    return AuthorizeResponse(authorization_url=url, state=state, expires_in=900)


@router.delete("/{account_id}", response_model=MessageResponse)
async def disconnect_account(
    account_id: uuid.UUID,
    ctx: WorkspaceContext = Depends(require_permission(Permission.INTEGRATION_MANAGE)),
) -> MessageResponse:
    await SocialAccountService(ctx.db).disconnect(ctx.workspace_id, account_id)
    return MessageResponse(message="Account disconnected")
