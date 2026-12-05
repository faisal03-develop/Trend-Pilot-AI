"""Role-based access control definitions.

Roles are ordered by privilege rank. Permissions are additive per role and can be
overridden per workspace member later without changing route code.
"""

from __future__ import annotations

from enum import StrEnum

from app.core.constants import RoleSlug
from app.core.exceptions import ForbiddenError


class Permission(StrEnum):
    WORKSPACE_VIEW = "workspace:view"
    WORKSPACE_MANAGE = "workspace:manage"
    MEMBER_VIEW = "member:view"
    MEMBER_INVITE = "member:invite"
    MEMBER_MANAGE = "member:manage"
    ROLE_MANAGE = "role:manage"
    SOURCE_VIEW = "source:view"
    SOURCE_MANAGE = "source:manage"
    SOURCE_COLLECT = "source:collect"
    TREND_VIEW = "trend:view"
    TREND_MANAGE = "trend:manage"
    RESEARCH_VIEW = "research:view"
    RESEARCH_GENERATE = "research:generate"
    CONTENT_VIEW = "content:view"
    CONTENT_CREATE = "content:create"
    CONTENT_EDIT = "content:edit"
    CONTENT_DELETE = "content:delete"
    CONTENT_APPROVE = "content:approve"
    CONTENT_PUBLISH = "content:publish"
    MEDIA_VIEW = "media:view"
    MEDIA_MANAGE = "media:manage"
    ANALYTICS_VIEW = "analytics:view"
    INTEGRATION_VIEW = "integration:view"
    INTEGRATION_MANAGE = "integration:manage"
    BILLING_VIEW = "billing:view"
    BILLING_MANAGE = "billing:manage"
    NOTIFICATION_VIEW = "notification:view"
    NOTIFICATION_MANAGE = "notification:manage"
    AUDIT_VIEW = "audit:view"
    ADMIN_MANAGE = "admin:manage"


_VIEWER: set[Permission] = {
    Permission.WORKSPACE_VIEW,
    Permission.MEMBER_VIEW,
    Permission.SOURCE_VIEW,
    Permission.TREND_VIEW,
    Permission.RESEARCH_VIEW,
    Permission.CONTENT_VIEW,
    Permission.MEDIA_VIEW,
    Permission.ANALYTICS_VIEW,
    Permission.INTEGRATION_VIEW,
    Permission.BILLING_VIEW,
    Permission.NOTIFICATION_VIEW,
}

_APPROVER: set[Permission] = _VIEWER | {
    Permission.CONTENT_APPROVE,
    Permission.NOTIFICATION_MANAGE,
}

_EDITOR: set[Permission] = _APPROVER | {
    Permission.SOURCE_COLLECT,
    Permission.TREND_MANAGE,
    Permission.RESEARCH_GENERATE,
    Permission.CONTENT_CREATE,
    Permission.CONTENT_EDIT,
    Permission.CONTENT_DELETE,
    Permission.CONTENT_PUBLISH,
    Permission.MEDIA_MANAGE,
}

_ADMIN: set[Permission] = _EDITOR | {
    Permission.WORKSPACE_MANAGE,
    Permission.MEMBER_INVITE,
    Permission.MEMBER_MANAGE,
    Permission.ROLE_MANAGE,
    Permission.SOURCE_MANAGE,
    Permission.INTEGRATION_MANAGE,
    Permission.BILLING_MANAGE,
    Permission.AUDIT_VIEW,
}

_OWNER: set[Permission] = set(Permission)


ROLE_PERMISSIONS: dict[str, set[Permission]] = {
    RoleSlug.VIEWER: _VIEWER,
    RoleSlug.APPROVER: _APPROVER,
    RoleSlug.EDITOR: _EDITOR,
    RoleSlug.ADMIN: _ADMIN,
    RoleSlug.OWNER: _OWNER,
}


def permissions_for_roles(roles: list[str] | set[str]) -> set[Permission]:
    granted: set[Permission] = set()
    for role in roles:
        granted |= ROLE_PERMISSIONS.get(str(role), set())
    return granted


def role_has_permission(role: str, permission: Permission) -> bool:
    return permission in ROLE_PERMISSIONS.get(role, set())


def ensure_permission(roles: list[str] | set[str], permission: Permission) -> None:
    if permission not in permissions_for_roles(roles):
        raise ForbiddenError(f"Missing required permission: {permission}", details={"permission": permission})
