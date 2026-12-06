# Data Source Integrations

All collectors implement a common contract in `app/integrations/data_sources/base.py` and return normalized `CollectedItem` objects.

## Hacker News

- Official Firebase API (`https://hacker-news.firebaseio.com/v0`).
- No credentials required.
- Retrieves top stories and item details.
- Engagement fields: `hn_score`, `hn_comments`.
- Respects rate-limit responses and raises a retryable collector error.

## RSS / Atom

- Configured per source with `feed_urls`.
- Parsed with `feedparser`.
- Uses entry id/link as external identity.
- HTML summaries are cleaned before storage.
- Handles malformed feeds by raising a collector error with context.

## News API

- Adapter exists for NewsAPI-compatible providers.
- Requires an API key in the source configuration.
- Disabled when no key is supplied.

## Reddit

Reddit access is **permission gated**:

- `REDDIT_ENABLED=false` by default.
- Requires `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET` and an approved user agent.
- When disabled, the collector raises `IntegrationDisabledError`; it never scrapes Reddit HTML.

## Google Trends

Google Trends is represented as a disabled adapter. The platform does not use unofficial scraping endpoints. Enable only when official API access is available.

## Deduplication

`CollectedItem.normalize()`:

1. trims and normalizes text,
2. removes tracking query parameters from URLs,
3. computes a stable `dedup_key` from source + external id + canonical URL.

Duplicate items update the existing raw item and append an immutable version instead of creating a second row.

## Failure handling

`CollectionError` rows capture error type, message, retryable flag and timestamp. A collection job finishes with counters for found, created, updated and skipped items.
