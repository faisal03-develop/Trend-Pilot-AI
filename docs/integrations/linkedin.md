# LinkedIn Integration

## Prerequisites

- A LinkedIn Developer app with **Sign In with LinkedIn using OpenID Connect** and
  **Share on LinkedIn** products added.
- The exact redirect URL registered in the app's **Auth** tab.
- `LINKEDIN_CLIENT_ID` and `LINKEDIN_CLIENT_SECRET` from the app's **Auth** tab.
- A currently supported Marketing API version. LinkedIn versions are supported
  for about one year; the default is `202611`.

## Configuration

```env
LINKEDIN_CLIENT_ID=
LINKEDIN_CLIENT_SECRET=
LINKEDIN_REDIRECT_URI=http://localhost:8000/api/v1/integrations/linkedin/callback/redirect
LINKEDIN_API_VERSION=202611
LINKEDIN_SCOPES=openid,profile,email,w_member_social
```

Use an HTTPS redirect URI in production and register the same value in the
LinkedIn app. The JSON callback at `/integrations/linkedin/callback` also works
for server-to-server testing.

## OAuth

1. `GET /integrations/linkedin/authorize` returns a LinkedIn authorization URL.
2. State is a signed JWT carrying a `linkedin_oauth` purpose and an encrypted PKCE verifier.
3. LinkedIn redirects to `/integrations/linkedin/callback/redirect` (browser) or
   `/integrations/linkedin/callback` (JSON API).
4. The callback validates state, exchanges the code with PKCE, fetches the profile and stores encrypted tokens.
5. The author URN is stored on the social account for publishing.

Scopes: `openid profile email w_member_social`.

## Publishing

- Uses the LinkedIn Posts API with the account's author URN.
- Sends an `Idempotency-Key` header derived from the publishing job.
- Re-checks the approval against the current content version immediately before publishing.
- Records every attempt in `publishing_attempts`, including provider request id and response status.

## Ambiguous results

Timeouts, connection drops and 5xx responses can leave the external state unknown. Such jobs are set to `needs_reconciliation` and are **not retried automatically**. An operator reviews LinkedIn and calls:

```
POST /publishing/jobs/{job_id}/reconcile
```

with either the confirmed external post id or a cancellation decision.

## Analytics

Post analytics require approved LinkedIn analytics permissions. Until those exist, `/analytics` returns `null` values and an explicit `unavailable_metrics` list. No engagement numbers are estimated or fabricated.

## Token refresh

Access tokens are refreshed before expiry. Refresh failures mark the account as needing reconnection and notify the workspace. Credentials are encrypted using the application `ENCRYPTION_KEY`.
