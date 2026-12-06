# Database Schema

All tables use UUID primary keys plus `created_at`/`updated_at` timestamps. Workspace-scoped tables include `workspace_id` with a cascading foreign key. JSON columns use PostgreSQL `JSONB` and fall back to `JSON` on SQLite for tests.

## Identity and tenancy

- `users` - account, profile, verification, superuser flag, preferences
- `refresh_tokens` - rotation chain, hashed token, reuse detection
- `email_verification_tokens`, `password_reset_tokens`
- `workspaces`, `workspace_members`, `workspace_invitations`
- `roles`, `permissions`, `role_permissions`

## Sources and collection

- `sources` - provider type, enablement, workspace ownership
- `source_configs` - versioned connector configuration
- `integration_sync_logs`
- `collection_jobs`, `collection_errors`
- `raw_items`, `raw_item_versions`, `source_metrics`

## Trends

- `trends` - canonical trend, lifecycle, score, first/last seen
- `trend_categories`
- `trend_sources`, `trend_observations`, `trend_metrics`
- `trend_tags`, `trend_watchlists`
- `trend_performance`

## Research and AI

- `research_jobs`, `research_reports`, `research_sources`, `research_findings`
- `ai_providers`, `ai_generation_jobs`, `ai_usage_logs`
- `prompt_templates`, `prompt_versions`

## Content and approvals

- `content_ideas`, `content_posts`, `content_versions`
- `content_variants`, `content_templates`, `content_tags`, `content_sources`
- `approvals`, `approval_history`, `approval_comments`
- `media_assets`, `media_variants`, `carousel_documents`, `carousel_slides`

## Publishing and analytics

- `social_accounts`, `integration_credentials`
- `scheduled_posts`, `publishing_jobs`, `publishing_attempts`, `publishing_errors`
- `published_posts`
- `post_analytics`, `engagement_metrics`, `analytics_snapshots`

## SaaS and operations

- `plans`, `subscriptions`, `subscription_usage`, `usage_events`, `invoices`
- `notifications`, `notification_preferences`
- `audit_logs`, `system_settings`

## Indexing notes

Composite indexes support the dominant access patterns:

- workspace + lifecycle/score/last-seen on `trends`
- workspace + published time on `raw_items` and `published_posts`
- post + metric name + measured time on `engagement_metrics`
- workspace + status on `content_posts`, `approvals` and `publishing`
- user + read + created on `notifications`

## Migrations

The initial migration is `apps/api/alembic/versions/20261204_a113f1a9ae8a_initial_schema.py` and creates 67 application tables. Never edit schema DDL by hand in production; create a new Alembic revision.
