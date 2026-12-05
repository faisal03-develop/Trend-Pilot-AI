"""Aggregate model imports so SQLAlchemy metadata is complete for Alembic."""

from app.modules.admin.models import SystemSetting
from app.modules.ai.models import AIGenerationJob, AIProvider, AIUsageLog, PromptTemplate, PromptVersion
from app.modules.analytics.models import (
    AnalyticsSnapshot,
    EngagementMetric,
    PostAnalytics,
)
from app.modules.approvals.models import Approval, ApprovalComment, ApprovalHistory
from app.modules.auth.models import EmailVerificationToken, PasswordResetToken, RefreshToken
from app.modules.billing.models import Invoice
from app.modules.content.models import (
    ContentIdea,
    ContentPost,
    ContentSource,
    ContentTag,
    ContentTemplate,
    ContentVariant,
    ContentVersion,
)
from app.modules.media.models import CarouselDocument, CarouselSlide, MediaAsset, MediaVariant
from app.modules.notifications.models import Notification, NotificationPreference
from app.modules.plans.models import Plan
from app.modules.publishing.models import (
    PublishedPost,
    PublishingAttempt,
    PublishingError,
    PublishingJob,
    ScheduledPost,
)
from app.modules.raw_data.models import (
    CollectionError,
    CollectionJob,
    RawItem,
    RawItemVersion,
    SourceMetric,
)
from app.modules.research.models import ResearchFinding, ResearchJob, ResearchReport, ResearchSource
from app.modules.roles.models import Permission, Role, RolePermission
from app.modules.social_accounts.models import IntegrationCredential, SocialAccount
from app.modules.sources.models import IntegrationSyncLog, Source, SourceConfig
from app.modules.subscriptions.models import Subscription, SubscriptionUsage
from app.modules.trends.models import (
    Trend,
    TrendCategory,
    TrendMetric,
    TrendObservation,
    TrendSource,
    TrendTag,
    TrendWatchlist,
)
from app.modules.usage_limits.models import UsageEvent
from app.modules.users.models import User
from app.modules.workspaces.models import Workspace, WorkspaceInvitation, WorkspaceMember

__all__ = [
    "AIGenerationJob",
    "AIProvider",
    "AIUsageLog",
    "AnalyticsSnapshot",
    "Approval",
    "ApprovalComment",
    "ApprovalHistory",
    "CarouselDocument",
    "CarouselSlide",
    "CollectionError",
    "CollectionJob",
    "ContentIdea",
    "ContentPost",
    "ContentSource",
    "ContentTag",
    "ContentTemplate",
    "ContentVariant",
    "ContentVersion",
    "EmailVerificationToken",
    "EngagementMetric",
    "IntegrationCredential",
    "IntegrationSyncLog",
    "Invoice",
    "MediaAsset",
    "MediaVariant",
    "Notification",
    "NotificationPreference",
    "PasswordResetToken",
    "Permission",
    "Plan",
    "PostAnalytics",
    "PromptTemplate",
    "PromptVersion",
    "PublishedPost",
    "PublishingAttempt",
    "PublishingError",
    "PublishingJob",
    "RawItem",
    "RawItemVersion",
    "RefreshToken",
    "ResearchFinding",
    "ResearchJob",
    "ResearchReport",
    "ResearchSource",
    "Role",
    "RolePermission",
    "ScheduledPost",
    "SocialAccount",
    "Source",
    "SourceConfig",
    "SourceMetric",
    "Subscription",
    "SubscriptionUsage",
    "SystemSetting",
    "Trend",
    "TrendCategory",
    "TrendMetric",
    "TrendObservation",
    "TrendSource",
    "TrendTag",
    "TrendWatchlist",
    "UsageEvent",
    "User",
    "Workspace",
    "WorkspaceInvitation",
    "WorkspaceMember",
]
