# Entity Relationships

```
User 1---* WorkspaceMember *---1 Workspace
Workspace 1---* WorkspaceInvitation
Workspace 1---* Source 1---* SourceConfig
Source 1---* RawItem 1---* RawItemVersion
RawItem *---1 Trend
Trend 1---* TrendObservation
Trend 1---* TrendMetric
Trend 1---* ContentPost
ContentPost 1---* ContentVersion
ContentPost 1---* ContentVariant
ContentPost 1---* MediaAsset
ContentVersion 1---* Approval
Approval 1---* ApprovalHistory
ContentVersion 1---* PublishingJob
PublishingJob 1---* PublishingAttempt
PublishingJob 1---1 PublishedPost
PublishedPost 1---* PostAnalytics
PublishedPost 1---* EngagementMetric
Workspace 1---* Subscription *---1 Plan
Workspace 1---* UsageEvent
Workspace 1---* AuditLog
User 1---* Notification
```

## Cardinality rules

- A trend can aggregate many raw items; a raw item belongs to at most one canonical trend.
- Content versions are immutable. Editions create a new version.
- An approval references exactly one content version. Editing content invalidates that approval by status.
- A published post references the publishing job that produced it and the social account that delivered it.
- Deleting a workspace cascades to tenant data; deleting a user preserves workspace data via `SET NULL` where appropriate.
- Credentials are stored separately from social accounts and encrypted at rest.
