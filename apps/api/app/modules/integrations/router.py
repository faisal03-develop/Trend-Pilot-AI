from __future__ import annotations

from urllib.parse import quote

from app.api.dependencies.auth import DbSession
from app.api.dependencies.workspace import WorkspaceContext, require_permission
from app.core.config import settings
from app.core.exceptions import AppError, BadRequestError
from app.core.logging import get_logger
from app.core.permissions import Permission
from app.modules.integrations.service import IntegrationService
from app.modules.social_accounts.schemas import ConnectCallbackResponse, IntegrationStatusRead, SocialAccountRead
from app.modules.social_accounts.service import SocialAccountService
from fastapi import APIRouter, Depends, Query
from fastapi.responses import RedirectResponse

router = APIRouter(prefix="/integrations", tags=["Integrations"])
logger = get_logger(__name__)


def _failure_reason(exc: Exception) -> str:
    """Short, non-sensitive code to show the user; details stay in the logs."""
    if isinstance(exc, AppError):
        return exc.code or exc.__class__.__name__
    return exc.__class__.__name__


@router.get("/status", response_model=IntegrationStatusRead)
async def integration_status(
    ctx: WorkspaceContext = Depends(require_permission(Permission.INTEGRATION_VIEW)),
) -> IntegrationStatusRead:
    return IntegrationStatusRead.model_validate(await IntegrationService(ctx.db).status(ctx.workspace_id))


@router.get("/linkedin/authorize")
async def linkedin_authorize(
    ctx: WorkspaceContext = Depends(require_permission(Permission.INTEGRATION_MANAGE)),
) -> dict:
    url, state = await SocialAccountService(ctx.db).authorize_url(ctx.workspace_id, ctx.user.id, "linkedin")
    return {"authorization_url": url, "state": state}


@router.get("/instagram/authorize")
async def instagram_authorize(
    ctx: WorkspaceContext = Depends(require_permission(Permission.INTEGRATION_MANAGE)),
) -> dict:
    url, state = await SocialAccountService(ctx.db).authorize_url(ctx.workspace_id, ctx.user.id, "instagram")
    return {"authorization_url": url, "state": state}


@router.get("/linkedin/callback", response_model=ConnectCallbackResponse)
async def linkedin_callback(
    db: DbSession,
    code: str | None = Query(default=None),
    state: str | None = Query(default=None),
    error: str | None = Query(default=None),
    error_description: str | None = Query(default=None),
) -> ConnectCallbackResponse:
    if error:
        raise BadRequestError(error_description or f"LinkedIn authorization failed: {error}", code="oauth_denied")
    if not code or not state:
        raise BadRequestError("LinkedIn callback is missing code or state", code="invalid_oauth_callback")
    account = await SocialAccountService(db).complete_oauth(code=code, state=state)
    return ConnectCallbackResponse(
        connected=True,
        account=SocialAccountRead.model_validate(account),
        message="LinkedIn account connected",
    )


@router.get("/linkedin/callback/redirect")
async def linkedin_callback_redirect(
    db: DbSession,
    code: str | None = Query(default=None),
    state: str | None = Query(default=None),
    error: str | None = Query(default=None),
) -> RedirectResponse:
    target = f"{settings.app_base_url}/settings/integrations/social-accounts"
    if error:
        return RedirectResponse(f"{target}?linkedin=error&reason={error}", status_code=302)
    if not code or not state:
        return RedirectResponse(f"{target}?linkedin=error&reason=missing_code", status_code=302)
    try:
        await SocialAccountService(db).complete_oauth(code=code, state=state)
        return RedirectResponse(f"{target}?linkedin=connected", status_code=302)
    except Exception as exc:  # noqa: BLE001 - never leak internal errors to the browser
        logger.exception("linkedin_oauth_callback_failed", extra={"reason": _failure_reason(exc)})
        reason = quote(_failure_reason(exc), safe="")
        return RedirectResponse(f"{target}?linkedin=error&reason={reason}", status_code=302)


@router.get("/instagram/callback", response_model=ConnectCallbackResponse)
async def instagram_callback(
    db: DbSession,
    code: str | None = Query(default=None),
    state: str | None = Query(default=None),
    error: str | None = Query(default=None),
    error_description: str | None = Query(default=None),
) -> ConnectCallbackResponse:
    if error:
        raise BadRequestError(error_description or f"Instagram authorization failed: {error}", code="oauth_denied")
    if not code or not state:
        raise BadRequestError("Instagram callback is missing code or state", code="invalid_oauth_callback")
    account = await SocialAccountService(db).complete_oauth(code=code, state=state)
    return ConnectCallbackResponse(
        connected=True,
        account=SocialAccountRead.model_validate(account),
        message="Instagram account connected",
    )


@router.get("/instagram/callback/redirect")
async def instagram_callback_redirect(
    db: DbSession,
    code: str | None = Query(default=None),
    state: str | None = Query(default=None),
    error: str | None = Query(default=None),
) -> RedirectResponse:
    target = f"{settings.app_base_url}/settings/integrations/social-accounts"
    if error:
        return RedirectResponse(f"{target}?instagram=error&reason={error}", status_code=302)
    if not code or not state:
        return RedirectResponse(f"{target}?instagram=error&reason=missing_code", status_code=302)
    try:
        await SocialAccountService(db).complete_oauth(code=code, state=state)
        return RedirectResponse(f"{target}?instagram=connected", status_code=302)
    except Exception as exc:  # noqa: BLE001 - never leak internal errors to the browser
        logger.exception("instagram_oauth_callback_failed", extra={"reason": _failure_reason(exc)})
        reason = quote(_failure_reason(exc), safe="")
        return RedirectResponse(f"{target}?instagram=error&reason={reason}", status_code=302)
