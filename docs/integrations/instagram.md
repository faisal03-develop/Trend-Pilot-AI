# Instagram Integration

TrendPilot uses **Instagram API with Instagram Login** (Business Login for
Instagram). It publishes to Instagram professional accounts without requiring a
linked Facebook Page.

## Prerequisites

- Instagram account converted to a **Business** or **Creator** account.
- Meta app with the **Instagram** product and **API setup with Instagram login**.
- Instagram App ID and App Secret from **Business login settings**.
- The exact OAuth redirect URI registered in the Meta app dashboard.
- Public HTTPS object storage for media. Local storage works only when
  `STORAGE_PUBLIC_BASE_URL` points at a public HTTPS host or tunnel.

## Configuration

```env
INSTAGRAM_APP_ID=
INSTAGRAM_APP_SECRET=
INSTAGRAM_REDIRECT_URI=http://localhost:8000/api/v1/integrations/instagram/callback/redirect
INSTAGRAM_API_VERSION=v27.0
INSTAGRAM_SCOPES=instagram_business_basic,instagram_business_content_publish

# Instagram fetches the image itself, so localhost cannot be used.
STORAGE_PROVIDER=s3
STORAGE_BUCKET=trendpilot-media
STORAGE_ACCESS_KEY=
STORAGE_SECRET_KEY=
STORAGE_PUBLIC_BASE_URL=https://cdn.example.com
```

For local development, either use S3/MinIO with a public HTTPS URL or expose the
API media route through a tunnel and set:

```env
STORAGE_PROVIDER=local
STORAGE_LOCAL_PATH=/tmp/trendpilot-media
STORAGE_PUBLIC_BASE_URL=https://your-tunnel.example.com/media-files
```

## OAuth

1. `GET /integrations/instagram/authorize` returns an Instagram authorization URL.
2. State is a signed JWT carrying an `instagram_oauth` purpose and the workspace.
3. Instagram redirects to `/integrations/instagram/callback/redirect` (browser)
   or `/integrations/instagram/callback` (JSON API).
4. The callback validates state, exchanges the code for a short-lived token,
   exchanges that for a 60-day long-lived token, fetches the profile and stores
   encrypted credentials.
5. Before expiry, the long-lived token is refreshed with its own value.

Scopes:

- `instagram_business_basic`
- `instagram_business_content_publish`

Instagram Login does not use PKCE. The generated PKCE verifier is retained in
the signed state for compatibility with the shared OAuth service but is ignored
by the Instagram adapter.

## Publishing

Instagram does not support text-only posts. An approved content item must have
an image attached before publishing. PDF carousels are not supported by the
Instagram publishing API; attach a single JPEG/PNG image and TrendPilot converts
it to JPEG. The publishing service:

1. Loads the current image from object storage.
2. Converts it to JPEG and center-crops it into Instagram's supported aspect
   ratio range (4:5 to 1.91:1).
3. Stores the result at `instagram/{workspace_id}/{asset_id}.jpg`.
4. Requires the resulting URL to be public HTTPS.
5. Creates a media container with `POST /<IG_ID>/media`.
6. Polls the container briefly until it reports `FINISHED`.
7. Publishes it with `POST /<IG_ID>/media_publish`.

The approval gate remains mandatory. The exact approved content version is
re-checked immediately before the API call.

## Rate limits and ambiguity

Instagram accounts are limited to 100 API-published posts in a rolling 24-hour
period. Carousels count as one post. Rate-limit responses are retried with backoff.

Instagram has no idempotency header. Timeouts and 5xx responses from
`media_publish` can mean the post was created, so the job is moved to
`needs_reconciliation` and is **never retried blindly**. An operator verifies the
Instagram account and resolves the job:

```
POST /publishing/jobs/{job_id}/reconcile
```

## Analytics

Instagram insights require an additional approved insights scope. Until that is
configured, analytics endpoints return `null` values with an explicit
`unavailable_metrics` list. No engagement numbers are estimated.

## Tests

`tests/test_instagram.py` mocks the Graph API and covers:

- Authorization URL and scopes
- Short-lived to long-lived token exchange
- Profile lookup and OAuth callback account creation
- Media container creation, readiness polling and publishing
- Timeout ambiguity, invalid-token auth mapping and rate-limit handling
- Text-only rejection
- JPEG conversion, cropping and public-URL validation
- Per-account credential storage
