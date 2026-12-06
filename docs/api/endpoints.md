# API Endpoints

Base URL: `/api/v1`. Except for registration, login, refresh, health and OAuth callbacks, endpoints require `Authorization: Bearer <access_token>`. Workspace endpoints also require `X-Workspace-ID`.

## Health

| Method | Path | Notes |
| --- | --- | --- |
| GET | `/health` | Liveness-style summary without Redis |
| GET | `/health/live` | Process alive |
| GET | `/health/ready` | Database + Redis readiness |

## Authentication

| Method | Path |
| --- | --- |
| POST | `/auth/register` |
| POST | `/auth/login` |
| POST | `/auth/refresh` |
| POST | `/auth/logout` |
| GET / PATCH | `/auth/me` |
| POST | `/auth/verify-email` |
| POST | `/auth/resend-verification` |
| POST | `/auth/forgot-password` |
| POST | `/auth/reset-password` |
| POST | `/auth/change-password` |
| POST | `/auth/deactivate` |

Refresh tokens rotate on every use. Reuse of a rotated token revokes the token family and returns `token_reuse_detected`.

## Users, workspaces and team

| Method | Path |
| --- | --- |
| GET | `/users` |
| GET | `/users/{user_id}` |
| GET / PATCH | `/users/me` |
| POST | `/users/{user_id}/reset-password` |
| GET / POST | `/workspaces` |
| GET / PATCH / DELETE | `/workspaces/{workspace_id}` |
| GET | `/workspaces/{workspace_id}/members` |
| POST | `/workspaces/{workspace_id}/invitations` |
| PATCH / DELETE | `/workspaces/{workspace_id}/members/{member_id}` |
| POST | `/workspaces/invitations/accept` |
| GET | `/team/members` |
| POST | `/team/invitations` |
| PATCH / DELETE | `/team/members/{member_id}` |
| GET | `/roles`, `/roles/permissions`, `/roles/{role_slug}/permissions` |
| GET | `/permissions`, `/permissions/roles/{role_slug}` |

## Sources and collection

| Method | Path |
| --- | --- |
| GET | `/sources` |
| GET | `/sources/types` |
| GET / POST | `/sources/configurations` |
| PATCH / DELETE | `/sources/configurations/{source_id}` |
| GET | `/sources/{source_id}` |
| POST | `/sources/{source_id}/collect` |
| GET | `/sources/{source_id}/logs` |
| GET | `/collections` |
| POST | `/collections/run` |
| GET | `/collections/{job_id}` |
| GET | `/raw-data/items`, `/raw-data/items/{item_id}` |
| GET | `/raw-data/jobs`, `/raw-data/jobs/{job_id}`, `/raw-data/jobs/{job_id}/errors` |

## Trends and research

| Method | Path |
| --- | --- |
| GET | `/trends` |
| GET | `/trends/{trend_id}` |
| GET | `/trends/{trend_id}/sources`, `/history`, `/breakdown` |
| POST | `/trends/{trend_id}/analyze` |
| GET / POST / DELETE | `/trends/{trend_id}/watchlist` |
| GET | `/trends/watchlist` |
| GET / POST | `/trends/categories` |
| POST | `/trends/refresh` |
| GET / POST | `/categories`, `/topics` |
| GET | `/categories` |
| GET / POST | `/research` |
| GET | `/research/{research_id}` |
| POST | `/research/{research_id}/regenerate` |

## Content, media and approvals

| Method | Path |
| --- | --- |
| POST | `/content/preview`, `/content/generate` |
| GET | `/content` |
| GET / PATCH / DELETE | `/content/{content_id}` |
| POST | `/content/{content_id}/regenerate`, `/duplicate`, `/submit-review`, `/sources`, `/variants` |
| GET | `/content/{content_id}/versions`, `/quality` |
| GET / POST | `/ideas`, `/ideas/generate` |
| GET / DELETE | `/ideas/{idea_id}` |
| GET / POST | `/content-templates` |
| DELETE | `/content-templates/{template_id}` |
| GET | `/media` |
| POST | `/media/upload`, `/media/images/generate` |
| GET / DELETE | `/media/{asset_id}` |
| GET / POST | `/media/carousels`, `/media/carousels/generate` |
| GET / DELETE | `/media/carousels/{carousel_id}` |
| PATCH | `/media/carousels/{carousel_id}/slides/{slide_id}` |
| GET | `/approvals`, `/approvals/{approval_id}` |
| POST | `/approvals/{approval_id}/approve`, `/reject`, `/request-changes`, `/comments` |

An approval is valid only for the exact content version it was created for. Submitting a new version invalidates older approvals.

## Publishing

| Method | Path |
| --- | --- |
| POST | `/publishing/publish` |
| GET | `/publishing/jobs`, `/publishing/jobs/{job_id}` |
| POST | `/publishing/jobs/{job_id}/cancel`, `/reconcile` |
| GET | `/publishing/published`, `/publishing/calendar` |
| POST | `/publishing/schedule` |
| GET | `/schedule` |
| PATCH / DELETE | `/schedule/{scheduled_id}` |

## Integrations and social accounts

| Method | Path |
| --- | --- |
| GET | `/integrations/status` |
| GET | `/integrations/linkedin/authorize`, `/callback`, `/callback/redirect` |
| GET | `/integrations/instagram/authorize`, `/callback`, `/callback/redirect` |
| GET | `/social-accounts` |
| GET / DELETE | `/social-accounts/{account_id}` |
| POST | `/social-accounts/linkedin/authorize` |
| POST | `/social-accounts/instagram/authorize` |

## Analytics

| Method | Path |
| --- | --- |
| GET | `/analytics/overview`, `/posts`, `/trends`, `/snapshots` |
| POST | `/analytics/sync` |

## AI and prompts

| Method | Path |
| --- | --- |
| GET | `/ai/status` |
| GET | `/ai/usage`, `/ai/usage/events`, `/ai/jobs`, `/ai/jobs/{job_id}` |
| GET | `/ai-usage`, `/ai-usage/events` |
| GET | `/prompts`, `/prompts/{template_id}/versions` |

## Notifications, SaaS and admin

| Method | Path |
| --- | --- |
| GET | `/notifications` |
| GET / PATCH | `/notifications/preferences` |
| POST | `/notifications/read-all` |
| GET | `/notifications/unread-count` |
| PATCH | `/notifications/{notification_id}/read` |
| GET | `/plans`, `/subscriptions`, `/usage` |
| GET | `/billing/plans`, `/billing/subscription`, `/billing/usage`, `/billing/invoices` |
| POST | `/billing/checkout` |
| GET | `/audit-logs` |
| GET / PUT | `/admin/settings`, `/admin/settings/{key}` |

## Errors

Errors use a consistent JSON envelope:

```json
{
  "error": {
    "code": "approval_required",
    "message": "Content must be approved before publishing",
    "details": {}
  }
}
```

Common status codes: `400` validation, `401` unauthenticated, `403` forbidden, `404` not found in this workspace, `409` conflict, `422` schema validation, `429` rate limited.
