# Data Flow

## 1. Collection

```
Source (HN/RSS/Reddit/News)
  -> Collector adapter
  -> CollectedItem.normalize() (URL canonicalisation, dedup key)
  -> RawItem + RawItemVersion
  -> CollectionJob counters + CollectionError on failure
```

Repeated collection of the same external item updates the existing `RawItem` and appends a new immutable version.

## 2. Trend intelligence

```
RawItem[] -> keyword/entity extraction -> similarity clustering
          -> Trend + TrendObservation + TrendSource + TrendMetric
          -> score_trend() -> breakdown (M, R, E, C, N)
          -> lifecycle classification
```

The score is always accompanied by a breakdown. Missing metrics are excluded and the weights are renormalised, not silently treated as zero.

Formula: `T = 0.30M + 0.25R + 0.20E + 0.15C + 0.10N`.

## 3. Research and content

```
Trend -> ResearchReport + verified ResearchSource + ResearchFinding
      -> ContentIdea / ContentPost
      -> ContentVersion (immutable)
      -> quality checks
```

Every generated variant is a version. Editing content creates a new version and invalidates any approval attached to an older version.

## 4. Approval and publishing

```
ContentVersion -> Approval (version-bound)
               -> PublishingJob (idempotency key)
               -> LinkedIn Posts API | Instagram Graph API
               -> PublishedPost
               -> PublishingAttempt
```

Before publishing, the service re-checks that the approval still targets the current content version. Instagram requires a JPEG image and a public HTTPS media URL, so the publishing service normalizes and stores the image before creating the media container. A publish with an ambiguous response is parked in `needs_reconciliation`; it is never retried blindly.

## 5. Analytics

```
PublishedPost -> platform metric fetch
              -> PostAnalytics (nulls + unavailable_metrics)
              -> EngagementMetric series
              -> AnalyticsSnapshot (daily)
```

Only real values returned by an approved platform API are stored. Unavailable metrics remain `null`.
