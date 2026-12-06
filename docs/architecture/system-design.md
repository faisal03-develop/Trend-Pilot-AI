# System Design

TrendPilot AI is a modular monolith with asynchronous workers. The API and workers share the same domain models and service layer; the boundary between them is the database and the Celery queue.

```
Browser / Next.js
       |
     Nginx
    /     \
 FastAPI   Web
    |       |
 PostgreSQL Redis
    |       |
 Celery workers + beat
    |
 External APIs: HN, RSS, Gemini, LinkedIn, Instagram, S3, SMTP
```

## Layers

Each domain module follows `router -> service -> repository -> models/schemas`:

- **Routers** validate input, resolve workspace context and permissions, and return schemas.
- **Services** own business rules, transactions and cross-module orchestration.
- **Repositories** encapsulate SQLAlchemy queries.
- **Models** are the persistence contract; **schemas** are the API contract.

## Multi-tenancy

Every workspace-scoped row carries `workspace_id`. `WorkspaceContext` resolves the workspace from a path parameter, the `X-Workspace-ID` header or a query parameter, then verifies active membership and the required permission. Repositories always filter by workspace; identifiers are never trusted without a workspace-scoped lookup.

## Long-running work

Collection, trend consolidation, research, content generation, media generation, publishing, analytics and notifications run as Celery tasks. API endpoints create durable job records and enqueue work; they do not block on external providers.

## Failure model

- External calls use timeouts and bounded retries.
- Ambiguous publishing outcomes become `needs_reconciliation` and require operator resolution.
- Collector failures are persisted as `CollectionError` rows with a retryable flag.
- Usage and AI calls are logged even when they fail, for auditability.
