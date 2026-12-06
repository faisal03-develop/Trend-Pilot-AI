# Roadmap

## Delivered

- Authentication, refresh rotation and reuse detection
- Workspaces, invitations, RBAC
- Hacker News, RSS and news collection with deduplication and versioning
- Transparent trend scoring, lifecycle and clustering
- Gemini generation with prompts, structured outputs and usage logging
- Research reports with verified sources
- Content generation, versioning, quality checks and approval workflow
- Media uploads, AI images and carousel PDFs
- LinkedIn OAuth, idempotent publishing and reconciliation
- Instagram API with Instagram Login, JPEG preparation and public-media publishing
- Scheduling, analytics snapshots and notifications
- Plans, usage limits, audit logs and admin settings
- Docker, Nginx, Alembic, tests and documentation

## Next

1. **LinkedIn and Instagram analytics access** - replace `unavailable_metrics` with real post metrics once approved.
2. **Payment provider** - Stripe or equivalent webhooks, invoices and dunning.
3. **Comment and reply management** - requires approved LinkedIn or Instagram permissions.
4. **Multi-platform adapters** - X, Mastodon and newsletter channels behind the existing publisher contract.
5. **Advanced trend clustering** - embeddings and entity resolution while keeping score explainability.
6. **Team collaboration** - inline comments, mentions and review inbox.
7. **Observability** - OpenTelemetry traces and dashboards.
8. **Enterprise controls** - SSO/SAML, SCIM, custom data retention and row-level security.

## Explicitly deferred

- Scraping platforms without API permission.
- Auto-publishing without human approval.
- Synthetic engagement or estimated reach metrics.
