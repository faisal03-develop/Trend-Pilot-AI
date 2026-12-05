from __future__ import annotations

from app.api.dependencies.workspace import WorkspaceContext, require_permission
from app.core.permissions import Permission
from app.modules.roles.schemas import PermissionRead, RolePermissionsRead
from app.modules.roles.service import RoleService
from fastapi import APIRouter, Depends

router = APIRouter(prefix="/permissions", tags=["Permissions"])


@router.get("", response_model=list[PermissionRead])
async def list_permissions(
    ctx: WorkspaceContext = Depends(require_permission(Permission.ROLE_MANAGE)),
) -> list[PermissionRead]:
    return [PermissionRead.model_validate(item) for item in await RoleService(ctx.db).permissions()]


@router.get("/roles/{role_slug}", response_model=RolePermissionsRead)
async def role_permissions(
    role_slug: str,
    ctx: WorkspaceContext = Depends(require_permission(Permission.ROLE_MANAGE)),
) -> RolePermissionsRead:
    return RolePermissionsRead(role=role_slug, permissions=await RoleService(ctx.db).role_permissions(role_slug))
