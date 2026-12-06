# Tenant Isolation

## Rules

1. Every workspace-owned table has a `workspace_id` foreign key.
2. Repositories require a workspace id for reads and writes.
3. A lookup by primary key always includes `workspace_id`; an ID from another tenant behaves like a missing record (`404`).
4. Permission checks are performed after membership resolution.
5. Cross-workspace references are validated when attaching sources, content, media and approvals.

## Context resolution

`WorkspaceContext` accepts the workspace from:

- a `{workspace_id}` path parameter,
- the `X-Workspace-ID` header,
- a `workspace_id` query parameter.

It then loads the active `WorkspaceMember` for the authenticated user. No endpoint trusts a workspace id without this check.

## Tests

The API test suite creates two workspaces and verifies that a user from one workspace receives `404` when accessing the other workspace's members. Additional tests assert approval and publishing behavior is workspace-scoped.

## Database-level notes

Foreign keys use `ON DELETE CASCADE` for tenant-owned records and `SET NULL` where historical attribution must survive user deletion. Production deployments may add PostgreSQL row-level security as defence in depth; the application does not rely on it.
