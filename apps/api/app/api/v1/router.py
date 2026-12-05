from __future__ import annotations

from fastapi import APIRouter

from app.modules.admin.router import router as admin_router
from app.modules.ai.router import router as ai_router
from app.modules.ai_usage.router import router as ai_usage_router
from app.modules.analytics.router import router as analytics_router
from app.modules.approvals.router import router as approvals_router
from app.modules.audit_logs.router import router as audit_router
from app.modules.auth.router import router as auth_router
from app.modules.billing.router import router as billing_router
from app.modules.categories.router import router as categories_router
from app.modules.collectors.router import router as collections_router
from app.modules.content.router import ideas_router
from app.modules.content.router import router as content_router
from app.modules.content_templates.router import router as content_templates_router
from app.modules.health.router import router as health_router
from app.modules.integrations.router import router as integrations_router
from app.modules.media.router import router as media_router
from app.modules.notifications.router import router as notifications_router
from app.modules.permissions.router import router as permissions_router
from app.modules.plans.router import router as plans_router
from app.modules.prompts.router import router as prompts_router
from app.modules.publishing.router import router as publishing_router
from app.modules.publishing.router import scheduling_router
from app.modules.raw_data.router import router as raw_data_router
from app.modules.research.router import router as research_router
from app.modules.roles.router import router as roles_router
from app.modules.social_accounts.router import router as social_accounts_router
from app.modules.sources.router import router as sources_router
from app.modules.subscriptions.router import router as subscriptions_router
from app.modules.team.router import router as team_router
from app.modules.topics.router import router as topics_router
from app.modules.trends.router import router as trends_router
from app.modules.usage_limits.router import router as usage_router
from app.modules.users.router import router as users_router
from app.modules.workspaces.router import router as workspaces_router

api_router = APIRouter()

for module_router in (
    health_router,
    auth_router,
    users_router,
    workspaces_router,
    team_router,
    roles_router,
    permissions_router,
    sources_router,
    collections_router,
    raw_data_router,
    categories_router,
    topics_router,
    trends_router,
    research_router,
    content_router,
    ideas_router,
    content_templates_router,
    media_router,
    approvals_router,
    publishing_router,
    scheduling_router,
    social_accounts_router,
    integrations_router,
    analytics_router,
    notifications_router,
    ai_router,
    ai_usage_router,
    prompts_router,
    plans_router,
    subscriptions_router,
    usage_router,
    billing_router,
    audit_router,
    admin_router,
):
    api_router.include_router(module_router)
