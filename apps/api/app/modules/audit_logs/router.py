from __future__ import annotations

from app.api.dependencies.pagination import PaginationDep
from app.api.dependencies.workspace import WorkspaceContext, require_permission
from app.core.permissions import Permission
from app.modules.audit_logs.repository import AuditRepository
from app.modules.audit_logs.schemas import AuditLogRead
from app.shared.schemas.common import Page
from fastapi import APIRouter, Depends, Query

router = APIRouter(prefix="/audit-logs", tags=["Audit Logs"])


@router.get("", response_model=Page[AuditLogRead])
async def list_audit_logs(
    ctx: WorkspaceContext = Depends(require_permission(Permission.AUDIT_VIEW)),
    pagination: PaginationDep = None,  # type: ignore[assignment]
    action: str | None = Query(default=None, max_length=128),
) -> Page[AuditLogRead]:
    items, total = await AuditRepository(ctx.db).list_items(
        ctx.workspace_id, action, (pagination.page - 1) * pagination.page_size, pagination.page_size
    )
    return Page.build(
        [AuditLogRead.model_validate(item) for item in items],
        total,
        pagination.page,
        pagination.page_size,
    )
