from __future__ import annotations

from enum import StrEnum


class ContentStatus(StrEnum):
    DRAFT = "draft"
    GENERATING = "generating"
    REVIEW_REQUIRED = "review_required"
    CHANGES_REQUESTED = "changes_requested"
    APPROVED = "approved"
    SCHEDULED = "scheduled"
    PUBLISHING = "publishing"
    PUBLISHED = "published"
    REJECTED = "rejected"
    FAILED = "failed"


class ContentFormat(StrEnum):
    TEXT = "text"
    IMAGE = "image"
    CAROUSEL = "carousel"


class TrendLifecycle(StrEnum):
    EMERGING = "emerging"
    GROWING = "growing"
    PEAKING = "peaking"
    DECLINING = "declining"


class ApprovalStatus(StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CHANGES_REQUESTED = "changes_requested"
    CANCELLED = "cancelled"
    INVALIDATED = "invalidated"


class PublishingStatus(StrEnum):
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    QUEUED = "queued"
    PUBLISHING = "publishing"
    PUBLISHED = "published"
    FAILED = "failed"
    AMBIGUOUS = "ambiguous"
    CANCELLED = "cancelled"


class ScheduledPostStatus(StrEnum):
    PENDING = "pending"
    QUEUED = "queued"
    PUBLISHED = "published"
    FAILED = "failed"
    CANCELLED = "cancelled"


class SourceType(StrEnum):
    HACKER_NEWS = "hackernews"
    RSS = "rss"
    REDDIT = "reddit"
    GOOGLE_TRENDS = "google_trends"
    NEWS = "news"


class SourceStatus(StrEnum):
    ACTIVE = "active"
    DISABLED = "disabled"
    ERROR = "error"
    PENDING = "pending"


class MediaType(StrEnum):
    IMAGE = "image"
    CAROUSEL_PDF = "carousel_pdf"
    DOCUMENT = "document"
    VIDEO = "video"


class NotificationType(StrEnum):
    APPROVAL_REQUESTED = "approval_requested"
    APPROVAL_RESULT = "approval_result"
    PUBLISHING_SUCCESS = "publishing_success"
    PUBLISHING_FAILED = "publishing_failed"
    SCHEDULED_REMINDER = "scheduled_reminder"
    INTEGRATION_DISCONNECTED = "integration_disconnected"
    USAGE_LIMIT_WARNING = "usage_limit_warning"
    SYSTEM = "system"


class SubscriptionStatus(StrEnum):
    TRIALING = "trialing"
    ACTIVE = "active"
    PAST_DUE = "past_due"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


class CollectionStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    PARTIAL = "partial"
    FAILED = "failed"


class ApprovalAction(StrEnum):
    SUBMITTED = "submitted"
    APPROVED = "approved"
    REJECTED = "rejected"
    CHANGES_REQUESTED = "changes_requested"
    INVALIDATED = "invalidated"
