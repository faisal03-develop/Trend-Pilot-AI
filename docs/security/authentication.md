# Authentication and Authorization

## Passwords

- Hashed with Argon2 (`argon2-cffi`).
- Rehashed automatically when parameters change.
- Minimum length is enforced by the registration schema.
- Password reset and email verification use single-use hashed tokens with expiry.

## Tokens

- Access token: short-lived JWT (`JWT_ACCESS_TOKEN_EXPIRE_MINUTES`, default 30).
- Refresh token: opaque token, stored hashed, rotated on every refresh.
- Each refresh token belongs to a rotation family.
- Reusing a rotated refresh token revokes the family and returns `token_reuse_detected`.
- Logout revokes the presented refresh token.
- Tokens include issuer and audience claims and are validated on every request.

## Sessions and state

JWTs are stateless, but the `users.is_active` flag and membership state are checked on every workspace request, so deactivation and removal take effect immediately.

## RBAC

Roles: `OWNER`, `ADMIN`, `EDITOR`, `APPROVER`, `VIEWER`.

Permissions are granular (for example `trend.view`, `content.edit`, `content.approve`, `publishing.execute`, `billing.view`, `role.manage`). Role-to-permission mapping is seeded into `roles`, `permissions` and `role_permissions`.

Guards:

- `require_permission(Permission.X)` returns a workspace context only when the user is an active member with the permission.
- Privilege escalation is blocked: non-owners cannot grant OWNER, and the last owner cannot be removed or demoted.
- Invitations are workspace-scoped, email-bound, expiring and single-use.

## Encryption

Integration credentials (OAuth tokens, API keys) are encrypted at rest with Fernet using `ENCRYPTION_KEY`. Tokens are never returned by read endpoints.

## Rate limiting

Redis-backed middleware limits:

- login attempts,
- password reset requests,
- general API requests.

Limits are configurable and return `429` with rate-limit headers.

## Operational guidance

- Rotate JWT and encryption keys through a planned migration; rotating `ENCRYPTION_KEY` requires re-encrypting stored credentials.
- Never commit `.env` or provider credentials.
- Use TLS at the edge and set secure cookie/header policies in the frontend.
- Review audit logs for role changes, approvals, publishing and admin settings.
