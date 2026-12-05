# TrendPilot AI

TrendPilot AI is a multi-tenant SaaS platform for **trend intelligence, AI-assisted research, multi-platform content operations, approval workflows and publishing analytics**. It combines a FastAPI backend, async PostgreSQL persistence, Redis/Celery background workers, Google Gemini generation and a Next.js dashboard.

> Status: production-oriented backend implementation. The frontend lives in `apps/web`.

## What is included

| Area | Capabilities |
| --- | --- |
| Identity | Argon2 passwords, JWT access tokens, rotating refresh tokens with reuse detection, email verification, password reset, account deactivation |
| Multi-tenancy | Workspaces, invitations, OWNER/ADMIN/EDITOR/APPROVER/VIEWER roles, granular RBAC, strict workspace isolation |
| Collection | Hacker News, RSS, NewsAPI-style feeds, Reddit (explicitly gated), raw item versioning, deduplication, collection jobs and errors |
| Trends | Transparent scoring `T = 0.30M + 0.25R + 0.20E + 0.15C + 0.10N`, lifecycle stages, clustering, observations, categories, tags, watchlists |
| AI | Provider abstraction with official `google-genai` Gemini adapter, structured outputs, versioned prompts, retries and usage/cost logging |
| Research | Verified source selection, research reports and findings with provenance |
| Content | Generation, preview, versioning, variants, quality checks, templates, source attachment and approval invalidation on edits |
| Media | Local/S3 storage, uploads, AI image generation, carousels and PDF rendering |
| Approvals | Approval bound to an exact content version; stale versions cannot be approved or published |
| Publishing | LinkedIn OAuth + PKCE, Instagram API with Instagram Login, scheduling, retries, ambiguous-result reconciliation (never blind retried) |
| Analytics | Real platform metrics only; unavailable values are returned as `null` with explicit `unavailable_metrics` |
| SaaS | Plans, subscriptions, usage limits, invoices, billing foundation (provider disabled by default) |
| Operations | Audit logs, notifications, health/readiness checks, structured logging, rate limiting, Docker Compose, Nginx, Alembic, pytest |

## Repository layout

```
apps/api                 FastAPI backend
  app/
    api/                 API router + shared dependencies
    core/                config, database, security, permissions, bootstrap
    integrations/        AI, social, storage, data-source adapters
    modules/             Domain modules (router -> service -> repository -> models)
    shared/              enums, schemas, middleware, utilities
    workers/             Celery app, tasks, beat schedule
  alembic/               Migrations
  tests/                 Unit, integration and API tests
apps/web                 Next.js dashboard
packages/                Shared frontend config and contracts
docs/                    Architecture, API, database, security and operations docs
infrastructure/          Dockerfiles, Nginx, Prometheus config
scripts/                 Setup, migration, seed, backup and deploy scripts
```

## Quick start (local)

Requirements: Python 3.12 (`uv` recommended), Node.js 22+, PostgreSQL 16+, Redis 7+.

```bash
cp .env.example .env
# Edit .env and set APP_SECRET_KEY, JWT_SECRET_KEY and ENCRYPTION_KEY

make setup
make migrate
make seed          # seeds roles, permissions, plans, categories

make dev           # http://localhost:8000/docs
```

Start background workers in separate terminals:

```bash
make worker
make beat
```

Start the dashboard:

```bash
npm install
npm run dev        # http://localhost:3000
```

### Docker Compose

```bash
cp .env.example .env
# Replace all change-me secrets before exposing the stack

docker compose up -d --build
# API:   http://localhost:8000
# Web:   http://localhost:3000
# Nginx: http://localhost:8080
```

The API container applies Alembic migrations on start. Seed reference data with:

```bash
docker compose exec api python /app/scripts/database/seed.py
```

Set `SEED_ADMIN_EMAIL` and `SEED_ADMIN_PASSWORD` in `.env` to create an initial superuser during seeding.

## Configuration

All settings are typed and validated in `apps/api/app/core/config.py`. `.env.example` documents every supported variable. Production startup fails if application, JWT or encryption secrets are left at their development defaults.

Generate an encryption key:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

## Database migrations

Schema changes are managed exclusively with Alembic.

```bash
make migrate                       # apply
make migration m="add table"       # autogenerate against the configured DATABASE_URL
```

## Tests

```bash
make test          # pytest
make test-cov      # coverage
make lint          # ruff
make typecheck     # mypy
```

The test suite uses SQLite + `aiosqlite` with the same SQLAlchemy models, so it runs without external services. Production uses PostgreSQL + `asyncpg`.

Covered scenarios include authentication and refresh-token reuse, workspace isolation, trend scoring, lifecycle classification, content quality checks, collector normalisation, Reddit gating, rate-limit handling, approval version binding, LinkedIn publishing idempotency and Instagram OAuth/media preparation.

## API

All endpoints are under `/api/v1`. Interactive documentation is available at `/docs` and the OpenAPI document at `/openapi.json`.

Authentication uses `Authorization: Bearer <access_token>`. Workspace-scoped endpoints accept the workspace via `X-Workspace-ID` header or a `{workspace_id}` path parameter.

Core groups: `auth`, `users`, `workspaces`, `team`, `roles`, `permissions`, `sources`, `collections`, `raw-data`, `categories`, `topics`, `trends`, `research`, `content`, `content-templates`, `media`, `approvals`, `publishing`, `scheduling`, `social-accounts`, `integrations`, `analytics`, `notifications`, `ai`, `prompts`, `plans`, `subscriptions`, `usage`, `billing`, `audit-logs`, `admin`, `health`.

See `docs/api/endpoints.md` for the endpoint map.

## Integration status

| Integration | Default | Notes |
| --- | --- | --- |
| Hacker News | Enabled | Official Firebase API, no key required |
| RSS / News feeds | Enabled | Feed URLs configured per source |
| Reddit | Disabled | Requires approved API credentials and `REDDIT_ENABLED=true` |
| Google Trends | Disabled | No unofficial scraping; requires official access |
| Gemini | Requires `GEMINI_API_KEY` | `AI_PROVIDER=gemini`; use `stub` only for development/tests |
| LinkedIn | Requires OAuth app credentials | `openid profile email w_member_social` |
| Instagram | Requires Meta app + public HTTPS media | `instagram_business_basic instagram_business_content_publish` |
| S3-compatible storage | Optional | Required for Instagram unless a public HTTPS media host/tunnel is configured |
| SMTP email | Optional | Falls back to a console sender |
| Billing provider | Disabled | No payment is reported successful without a real webhook |

Setup guides: `docs/integrations/linkedin.md` and `docs/integrations/instagram.md`.

### Analytics honesty

LinkedIn and Instagram post-level analytics are **not fabricated**. Until approved analytics permissions are available, posts report `null` metrics together with an explicit `unavailable_metrics` list. The same rule applies to every collector and platform adapter.

### Publishing safety

- Content must be approved at the exact version being published.
- LinkedIn publishing uses an idempotency key and `Idempotency-Key` header.
- Instagram has no idempotency header; a publish timeout or 5xx is treated as ambiguous, never blindly retried.
- Ambiguous or timeout outcomes move a job to `needs_reconciliation`; the scheduler never retries them automatically.
- Failed jobs are retried only when the provider returns a clearly retryable response.

## Production checklist

- [ ] Strong `APP_SECRET_KEY`, `JWT_SECRET_KEY`, `ENCRYPTION_KEY`
- [ ] `APP_ENV=production` and `APP_DEBUG=false`
- [ ] Managed PostgreSQL with backups (`scripts/database/backup.sh`)
- [ ] Redis with persistence and authentication
- [ ] TLS termination and security headers at the edge
- [ ] Real Gemini, LinkedIn, Instagram, S3 and SMTP credentials
- [ ] `BILLING_ENABLED=true` only after a payment provider is integrated
- [ ] Worker and beat processes supervised and monitored
- [ ] Log aggregation and `SENTRY_DSN` configured
- [ ] Rate limits reviewed for expected traffic

## License

Proprietary. See `LICENSE`.
