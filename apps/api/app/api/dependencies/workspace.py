from __future__ import annotations

import uuid
from collections.abc import Callable
from dataclasses import dataclass

from fastapi import Depends, Header, Query, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.auth import CurrentUser, DbSession
from app.core.exceptions import ForbiddenError, NotFoundError
from app.core.logging import workspace_id_ctx
from app.core.permissions import Permission, ensure_permission, permissions_for_roles
from app.modules.users.models import User
from app.modules.workspaces.models import Workspace, WorkspaceMember


@dataclass(slots=True)
class WorkspaceContext:
    workspace: Workspace
    member: WorkspaceMember
    user: User
    roles: list[str]
    permissions: set[Permission]
    db: AsyncSession

    @property
    def workspace_id(self) -> uuid.UUID:
        return self.workspace.id

    def has(self, permission: Permission) -> bool:
        return permission in self.permissions


async def resolve_workspace_id(
    request: Request,
    workspace_header: str | None = Header(default=None, alias="X-Workspace-ID"),
    workspace_query: uuid.UUID | None = Query(default=None, alias="workspace_id", include_in_schema=False),
) -> uuid.UUID:
    candidate = workspace_query
    if candidate is None:
        raw_path_value = request.path_params.get("workspace_id")
        if raw_path_value:
            try:
                candidate = uuid.UUID(str(raw_path_value))
            except ValueError as exc:
                raise ForbiddenError("Invalid workspace path parameter", code="invalid_workspace") from exc
    if candidate is None and workspace_header:
        try:
            candidate = uuid.UUID(workspace_header)
        except ValueError as exc:
            raise ForbiddenError("Invalid workspace header", code="invalid_workspace") from exc
    if candidate is None:
        raise ForbiddenError(
            "Workspace context is required. Send X-Workspace-ID or include workspace_id in the path.",
            code="workspace_required",
        )
    return candidate


async def get_workspace_context(
    user: CurrentUser,
    db: DbSession,
    workspace_id: uuid.UUID = Depends(resolve_workspace_id),
) -> WorkspaceContext:
    workspace = await db.get(Workspace, workspace_id)
    if workspace is None or not workspace.is_active:
        raise NotFoundError("Workspace not found", code="workspace_not_found")
    membership = (
        await db.execute(
            select(WorkspaceMember).where(
                WorkspaceMember.workspace_id == workspace_id,
                WorkspaceMember.user_id == user.id,
                WorkspaceMember.is_active.is_(True),
            )
        )
    ).scalar_one_or_none()
    if membership is None and not user.is_superuser:
        # Deliberately indistinguishable from a missing workspace.
        raise NotFoundError("Workspace not found", code="workspace_not_found")
    if membership is None:
        raise ForbiddenError("Superuser has no membership context for this workspace")
    workspace_id_ctx.set(str(workspace.id))
    roles = [membership.role]
    return WorkspaceContext(
        workspace=workspace,
        member=membership,
        user=user,
        roles=roles,
        permissions=permissions_for_roles(roles),
        db=db,
    )


WorkspaceDep = Depends(get_workspace_context)


def require_permission(permission: Permission) -> Callable:
    async def dependency(ctx: WorkspaceContext = Depends(get_workspace_context)) -> WorkspaceContext:
        ensure_permission(ctx.roles, permission)
        return ctx

    return dependency


def require_any_permission(*permissions: Permission) -> Callable:
    async def dependency(ctx: WorkspaceContext = Depends(get_workspace_context)) -> WorkspaceContext:
        if not any(ctx.has(permission) for permission in permissions):
            raise ForbiddenError(
                "Missing required permission",
                details={"permissions": [str(p) for p in permissions]},
            )
        return ctx

    return dependency


def require_role(*roles: str) -> Callable:
    async def dependency(ctx: WorkspaceContext = Depends(get_workspace_context)) -> WorkspaceContext:
        if ctx.member.role not in roles:
            raise ForbiddenError("Insufficient workspace role", details={"allowed_roles": list(roles)})
        return ctx

    return dependency
