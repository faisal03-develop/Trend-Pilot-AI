from __future__ import annotations

import base64
import hashlib
import uuid
from datetime import UTC, datetime, timedelta

import jwt
from app.core.config import settings
from app.core.exceptions import BadRequestError, IntegrationNotConfiguredError, NotFoundError
from app.core.logging import get_logger
from app.core.security import decrypt_secret, encrypt_secret, generate_opaque_token
from app.integrations.social import (
    AccountProfile,
    SocialAuthError,
    SocialIntegrationError,
    get_publisher,
    platform_statuses,
)
from app.integrations.social.base import OAuthTokens
from app.modules.social_accounts.models import IntegrationCredential, SocialAccount
from app.modules.social_accounts.repository import (
    ACCESS_TOKEN,
    REFRESH_TOKEN,
    SocialAccountRepository,
)
from app.modules.usage_limits.service import UsageLimitService
from sqlalchemy.ext.asyncio import AsyncSession

STATE_TTL_MINUTES = 15
# Refresh a little before expiry. Instagram long-lived tokens cannot be
# refreshed after they expire, so waiting for expiry would strand the account.
TOKEN_REFRESH_WINDOW = timedelta(days=7)

logger = get_logger(__name__)


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode().rstrip("=")


def _default_scopes(platform: str) -> list[str]:
    return settings.instagram_scopes if platform == "instagram" else settings.linkedin_scopes


def _configuration_hint(platform: str) -> str:
    if platform == "instagram":
        return "Set INSTAGRAM_APP_ID and INSTAGRAM_APP_SECRET."
    return "Set LINKEDIN_CLIENT_ID and LINKEDIN_CLIENT_SECRET."


class SocialAccountService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = SocialAccountRepository(db)

    async def list_items(self, workspace_id: uuid.UUID, platform: str | None = None) -> list[SocialAccount]:
        return await self.repo.list_items(workspace_id, platform)

    async def get(self, workspace_id: uuid.UUID, account_id: uuid.UUID) -> SocialAccount:
        account = await self.repo.get(workspace_id, account_id)
        if account is None:
            raise NotFoundError("Social account not found", code="social_account_not_found")
        return account

    async def authorize_url(
        self, workspace_id: uuid.UUID, user_id: uuid.UUID, platform: str = "linkedin"
    ) -> tuple[str, str]:
        normalized = platform.strip().lower()
        try:
            publisher = get_publisher(normalized)
        except SocialIntegrationError as exc:
            raise BadRequestError(str(exc), code="unsupported_platform") from exc
        if not publisher.configured:
            raise IntegrationNotConfiguredError(
                f"{publisher.platform.title()} OAuth is not configured. {_configuration_hint(publisher.platform)}",
                code=f"{publisher.platform}_not_configured",
            )
        verifier = generate_opaque_token(48)
        challenge = _b64url(hashlib.sha256(verifier.encode()).digest())
        nonce = generate_opaque_token(16)
        state = jwt.encode(
            {
                "sub": str(workspace_id),
                "uid": str(user_id),
                "purpose": f"{publisher.platform}_oauth",
                "platform": publisher.platform,
                "verifier": encrypt_secret(verifier),
                "nonce": nonce,
                "exp": int((datetime.now(UTC) + timedelta(minutes=STATE_TTL_MINUTES)).timestamp()),
                "iat": int(datetime.now(UTC).timestamp()),
            },
            settings.jwt_secret_key,
            algorithm=settings.jwt_algorithm,
        )
        return publisher.authorization_url(state=state, code_challenge=challenge), state

    async def complete_oauth(self, *, code: str, state: str) -> SocialAccount:
        try:
            payload = jwt.decode(state, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        except jwt.InvalidTokenError as exc:
            raise BadRequestError("OAuth state is invalid or expired", code="invalid_oauth_state") from exc
        platform = str(payload.get("platform") or "linkedin").lower()
        expected_purpose = f"{platform}_oauth"
        # Accept states created before Instagram support was added.
        valid_purposes = {expected_purpose, "linkedin_oauth"} if platform == "linkedin" else {expected_purpose}
        if payload.get("purpose") not in valid_purposes:
            raise BadRequestError("OAuth state purpose is invalid", code="invalid_oauth_state")
        workspace_id = uuid.UUID(payload["sub"])
        user_id = uuid.UUID(payload["uid"])
        verifier = decrypt_secret(payload["verifier"])
        try:
            publisher = get_publisher(platform)
        except SocialIntegrationError as exc:
            raise BadRequestError(str(exc), code="unsupported_platform") from exc
        try:
            tokens = await publisher.exchange_code(code=code, code_verifier=verifier)
            profile = await publisher.fetch_profile(tokens.access_token)
        except SocialIntegrationError as exc:
            raise BadRequestError(str(exc), code="oauth_exchange_failed") from exc
        account = await self.repo.get_by_external(workspace_id, publisher.platform, profile.external_account_id)
        capabilities = await self._fetch_capabilities(publisher)
        scopes = (
            [scope for scope in (tokens.scope or "").replace(",", " ").split() if scope]
            if tokens.scope
            else _default_scopes(publisher.platform)
        )
        if account is None:
            await UsageLimitService(self.db).check_and_record(
                workspace_id=workspace_id,
                user_id=user_id,
                metric="connected_accounts",
                source="oauth_connect",
                enforce=True,
            )
            account = SocialAccount(
                workspace_id=workspace_id,
                platform=publisher.platform,
                external_account_id=profile.external_account_id,
                display_name=profile.display_name,
                avatar_url=profile.avatar_url,
                account_type=profile.account_type,
                status="connected",
                scopes=scopes,
                capabilities=capabilities,
                connected_by_id=user_id,
                meta=self._account_meta(publisher.platform, profile),
            )
            self.db.add(account)
            await self.db.flush()
        else:
            account.status = "connected"
            account.display_name = profile.display_name or account.display_name
            account.avatar_url = profile.avatar_url or account.avatar_url
            account.account_type = profile.account_type or account.account_type
            account.scopes = scopes
            account.capabilities = capabilities
            account.last_error = None
            account.connected_by_id = user_id
            account.meta = {**(account.meta or {}), **self._account_meta(publisher.platform, profile)}
        await self._store_tokens(workspace_id, account.id, tokens)
        await self.db.commit()
        await self.db.refresh(account)
        return account

    @staticmethod
    def _account_meta(platform: str, profile: AccountProfile) -> dict:
        if platform == "instagram":
            author_urn = profile.external_account_id
        else:
            author_urn = f"urn:li:person:{profile.external_account_id}"
        return {"email": profile.email, "author_urn": author_urn, **profile.meta}

    async def _store_tokens(self, workspace_id: uuid.UUID, account_id: uuid.UUID, tokens: OAuthTokens) -> None:
        expires_at = datetime.now(UTC) + timedelta(seconds=tokens.expires_in) if tokens.expires_in else None
        # IntegrationCredential keys are unique per workspace, type and key.
        # Scope the key to the account so a workspace can connect more than one
        # account per platform without colliding.
        credential_key = str(account_id)
        for credential_type, value in ((ACCESS_TOKEN, tokens.access_token), (REFRESH_TOKEN, tokens.refresh_token)):
            if not value:
                continue
            existing = await self.repo.credential(workspace_id, account_id, credential_type)
            if existing is None:
                self.db.add(
                    IntegrationCredential(
                        workspace_id=workspace_id,
                        social_account_id=account_id,
                        credential_type=credential_type,
                        credential_key=credential_key,
                        encrypted_value=encrypt_secret(value),
                        expires_at=expires_at if credential_type == ACCESS_TOKEN else None,
                    )
                )
            else:
                existing.encrypted_value = encrypt_secret(value)
                existing.expires_at = expires_at if credential_type == ACCESS_TOKEN else None
        account = await self.db.get(SocialAccount, account_id)
        if account is not None:
            account.token_expires_at = expires_at

    async def _fetch_capabilities(self, publisher) -> dict:
        if publisher.platform == "instagram":
            return {
                "text_post": False,
                "image_post": True,
                "analytics": False,
                "media_url_required": True,
                "analytics_notes": "Instagram insights require an additional approved insights scope.",
            }
        return {
            "text_post": True,
            "image_post": True,
            "analytics": False,
            "media_url_required": False,
            "analytics_notes": "LinkedIn post analytics require additional approved API access.",
        }

    async def access_token(self, account: SocialAccount) -> str:
        credential = await self.repo.credential(account.workspace_id, account.id, ACCESS_TOKEN)
        if credential is None:
            raise SocialAuthError(f"No stored {account.platform.title()} credential; reconnect the account")
        now = datetime.now(UTC)
        expires_at = credential.expires_at
        if expires_at is not None and expires_at.tzinfo is None:
            # SQLite returns naive datetimes even for timezone-aware columns.
            expires_at = expires_at.replace(tzinfo=UTC)
        if expires_at is not None:
            expired = expires_at <= now
            expiring = not expired and expires_at - now <= TOKEN_REFRESH_WINDOW
            if expired or expiring:
                refreshed = await self._refresh(account, proactive=not expired)
                if refreshed:
                    credential = await self.repo.credential(account.workspace_id, account.id, ACCESS_TOKEN)
                    if credential is None:
                        raise SocialAuthError(f"{account.platform.title()} token refresh failed")
                elif expired:
                    raise SocialAuthError(f"{account.platform.title()} access token expired; reconnect the account")
        return decrypt_secret(credential.encrypted_value)

    async def _refresh(self, account: SocialAccount, *, proactive: bool = False) -> bool:
        refresh_credential = await self.repo.credential(account.workspace_id, account.id, REFRESH_TOKEN)
        if refresh_credential is None:
            if proactive:
                return False
            account.status = "expired"
            account.last_error = "Access token expired and no refresh token is stored"
            await self.db.commit()
            raise SocialAuthError(f"{account.platform.title()} access token expired; reconnect the account")
        publisher = get_publisher(account.platform)
        try:
            tokens = await publisher.refresh_access_token(decrypt_secret(refresh_credential.encrypted_value))
        except SocialIntegrationError as exc:
            if proactive:
                # The current token is still valid; retry on a later use.
                logger.warning(
                    "social_token_proactive_refresh_failed",
                    extra={"platform": account.platform, "account_id": str(account.id), "error": str(exc)},
                )
                return False
            account.status = "error"
            account.last_error = str(exc)[:1000]
            await self.db.commit()
            raise SocialAuthError(f"{account.platform.title()} token refresh failed: {exc}") from exc
        await self._store_tokens(account.workspace_id, account.id, tokens)
        await self.db.commit()
        return True

    async def disconnect(self, workspace_id: uuid.UUID, account_id: uuid.UUID) -> SocialAccount:
        account = await self.get(workspace_id, account_id)
        for credential in await self.repo.credentials_for_account(account.id):
            await self.db.delete(credential)
        account.status = "disconnected"
        account.last_error = None
        await self.db.commit()
        await self.db.refresh(account)
        return account

    async def status(self, workspace_id: uuid.UUID) -> dict:
        accounts = await self.repo.list_items(workspace_id)
        connected_counts: dict[str, int] = {}
        for account in accounts:
            if account.status == "connected":
                connected_counts[account.platform] = connected_counts.get(account.platform, 0) + 1
        return {
            "platforms": [
                {**status, "connected_accounts": connected_counts.get(status["platform"], 0)}
                for status in platform_statuses()
            ],
            "accounts": accounts,
        }
