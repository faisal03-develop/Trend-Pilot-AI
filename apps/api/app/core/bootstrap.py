"""Reference data seeding and workspace provisioning."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.constants import DEFAULT_WORKSPACE_CATEGORIES, RoleSlug
from app.core.logging import get_logger
from app.core.permissions import ROLE_PERMISSIONS, Permission
from app.modules.plans.models import Plan
from app.modules.roles.models import Permission as PermissionModel
from app.modules.roles.models import Role, RolePermission
from app.modules.subscriptions.models import Subscription
from app.modules.trends.models import TrendCategory
from app.modules.users.models import User
from app.modules.workspaces.models import Workspace, WorkspaceMember
from app.shared.utils.normalization import slugify

logger = get_logger(__name__)

ROLE_LABELS = {
    RoleSlug.OWNER: "Owner",
    RoleSlug.ADMIN: "Admin",
    RoleSlug.EDITOR: "Editor",
    RoleSlug.APPROVER: "Approver",
    RoleSlug.VIEWER: "Viewer",
}

PLAN_DEFINITIONS: list[dict[str, Any]] = [
    {
        "slug": "free",
        "name": "Free",
        "description": "Explore trend intelligence and generate limited content.",
        "price_cents": 0,
        "limits": {
            "ai_generations_per_month": settings.free_plan_ai_generations,
            "connected_accounts": settings.free_plan_connected_accounts,
            "publishings_per_month": 20,
            "source_collections_per_day": 50,
            "workspace_members": 3,
        },
        "features": {"trend_discovery": True, "linkedin_publishing": True, "analytics": "basic"},
    },
    {
        "slug": "pro",
        "name": "Pro",
        "description": "For creators and small teams publishing consistently.",
        "price_cents": 2900,
        "limits": {
            "ai_generations_per_month": 1000,
            "connected_accounts": 3,
            "publishings_per_month": 300,
            "source_collections_per_day": 500,
            "workspace_members": 10,
        },
        "features": {"trend_discovery": True, "linkedin_publishing": True, "analytics": "full", "carousels": True},
    },
    {
        "slug": "business",
        "name": "Business",
        "description": "For teams that need scale, approvals and auditability.",
        "price_cents": 9900,
        "limits": {
            "ai_generations_per_month": 10000,
            "connected_accounts": 15,
            "publishings_per_month": 2000,
            "source_collections_per_day": 5000,
            "workspace_members": 50,
        },
        "features": {
            "trend_discovery": True,
            "linkedin_publishing": True,
            "analytics": "full",
            "carousels": True,
            "audit": True,
        },
    },
]


async def seed_reference_data(db: AsyncSession, *, commit: bool = True) -> None:
    """Idempotently seed roles, permissions, plans and system trend categories."""
    permissions: dict[str, PermissionModel] = {}
    for permission in Permission:
        existing = (
            await db.execute(select(PermissionModel).where(PermissionModel.slug == str(permission)))
        ).scalar_one_or_none()
        if existing is None:
            existing = PermissionModel(slug=str(permission), description=permission.name.replace("_", " ").title())
            db.add(existing)
            await db.flush()
        permissions[str(permission)] = existing

    roles: dict[str, Role] = {}
    for role_slug, label in ROLE_LABELS.items():
        existing_role = (await db.execute(select(Role).where(Role.slug == str(role_slug)))).scalar_one_or_none()
        if existing_role is None:
            existing_role = Role(slug=str(role_slug), name=label, description=f"{label} workspace role", is_system=True)
            db.add(existing_role)
            await db.flush()
        roles[str(role_slug)] = existing_role

    existing_links = {
        (str(row.role_id), str(row.permission_id)) for row in (await db.execute(select(RolePermission))).scalars().all()
    }
    for role_key, role in roles.items():
        for permission in ROLE_PERMISSIONS[role_key]:
            key = (str(role.id), str(permissions[str(permission)].id))
            if key not in existing_links:
                db.add(RolePermission(role_id=role.id, permission_id=permissions[str(permission)].id))
                existing_links.add(key)

    for definition in PLAN_DEFINITIONS:
        existing_plan = (await db.execute(select(Plan).where(Plan.slug == definition["slug"]))).scalar_one_or_none()
        if existing_plan is None:
            db.add(
                Plan(
                    slug=definition["slug"],
                    name=definition["name"],
                    description=definition["description"],
                    price_cents=definition["price_cents"],
                    limits=definition["limits"],
                    features=definition["features"],
                    is_active=True,
                    is_public=True,
                )
            )
        else:
            existing_plan.limits = definition["limits"]
            existing_plan.features = definition["features"]

    for name in DEFAULT_WORKSPACE_CATEGORIES:
        slug = slugify(name)
        existing_category = (
            await db.execute(
                select(TrendCategory).where(TrendCategory.workspace_id.is_(None), TrendCategory.slug == slug)
            )
        ).scalar_one_or_none()
        if existing_category is None:
            db.add(
                TrendCategory(
                    workspace_id=None,
                    name=name,
                    slug=slug,
                    keywords=[token for token in name.lower().split()],
                    is_system=True,
                )
            )
    await db.flush()
    if commit:
        await db.commit()


async def _unique_workspace_slug(db: AsyncSession, base: str) -> str:
    candidate = slugify(base) or f"workspace-{uuid.uuid4().hex[:8]}"
    suffix = 0
    while True:
        value = candidate if suffix == 0 else f"{candidate}-{suffix}"
        exists = (await db.execute(select(Workspace.id).where(Workspace.slug == value))).scalar_one_or_none()
        if exists is None:
            return value
        suffix += 1


async def provision_workspace(
    db: AsyncSession,
    *,
    owner: User,
    name: str,
    slug: str | None = None,
    timezone: str = "UTC",
    commit: bool = False,
) -> Workspace:
    """Create a workspace, owner membership and free subscription."""
    workspace = Workspace(
        name=name.strip(),
        slug=await _unique_workspace_slug(db, slug or name),
        owner_id=owner.id,
        timezone=timezone,
        settings={"brand_voice": {}, "writing_style": "professional"},
    )
    db.add(workspace)
    await db.flush()
    db.add(
        WorkspaceMember(
            workspace_id=workspace.id,
            user_id=owner.id,
            role=str(RoleSlug.OWNER),
            joined_at=datetime.now(UTC),
            is_active=True,
        )
    )
    free_plan = (await db.execute(select(Plan).where(Plan.slug == settings.default_plan_slug))).scalar_one_or_none()
    if free_plan is not None:
        now = datetime.now(UTC)
        db.add(
            Subscription(
                workspace_id=workspace.id,
                plan_id=free_plan.id,
                status="active",
                current_period_start=now,
                current_period_end=now + timedelta(days=30),
            )
        )
    await db.flush()
    if commit:
        await db.commit()
    return workspace


async def ensure_user_workspace(db: AsyncSession, user: User) -> Workspace:
    existing = (
        (
            await db.execute(
                select(Workspace)
                .join(WorkspaceMember, WorkspaceMember.workspace_id == Workspace.id)
                .where(WorkspaceMember.user_id == user.id, WorkspaceMember.is_active.is_(True))
                .order_by(Workspace.created_at.asc())
            )
        )
        .scalars()
        .first()
    )
    if existing:
        return existing
    return await provision_workspace(db, owner=user, name=f"{user.full_name}'s Workspace", commit=False)
