# Product Requirements

## Vision

Help small B2B content teams find emerging trends early, understand why they matter, and turn them into well-sourced LinkedIn or Instagram content without sacrificing editorial control.

## Personas

- **Owner / Admin** - configures workspace, roles, sources, billing and integrations.
- **Editor** - collects trends, runs research, drafts and versions content.
- **Approver** - reviews a specific content version and approves or requests changes.
- **Viewer** - consumes trends, research and analytics without editing.

## Core user stories

1. As an editor, I can connect trend sources and trigger collection.
2. As an editor, I can see a ranked trend list with an explainable score breakdown.
3. As an editor, I can open a trend and review its sources and history.
4. As an editor, I can generate a research brief with verified sources.
5. As an editor, I can generate LinkedIn or Instagram content from a trend and edit it into a new version.
6. As an editor, I can attach media, carousels and sources to content.
7. As an editor, I can submit a content version for approval.
8. As an approver, I can approve, reject or request changes with comments.
9. As an editor, I can schedule or publish only approved content to a connected LinkedIn profile or Instagram professional account.
10. As an owner, I can invite members and assign roles.
11. As an owner, I can see usage against the plan.
12. As a viewer, I can see real analytics; unavailable metrics are clearly marked.

## Non-functional requirements

- Workspace isolation on every tenant-scoped request.
- No publishing without approval of the exact current version.
- No fabricated analytics, citations or engagement metrics.
- All secrets from environment, never committed.
- Durable long-running jobs with observable status.
- Transparent, reproducible trend scoring.
- API documented via OpenAPI and covered by automated tests.

## Out of scope (current release)

- Multi-platform publishing beyond LinkedIn and Instagram.
- Payment provider integration (billing foundation only).
- Automated image/video analytics.
- Unofficial scraping of Reddit or Google Trends.
