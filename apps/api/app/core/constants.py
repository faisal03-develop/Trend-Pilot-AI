"""Application-wide constants."""

from __future__ import annotations

from enum import StrEnum

API_V1_PREFIX = "/api/v1"
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100


class Environment(StrEnum):
    DEVELOPMENT = "development"
    TESTING = "testing"
    STAGING = "staging"
    PRODUCTION = "production"


class RoleSlug(StrEnum):
    OWNER = "owner"
    ADMIN = "admin"
    EDITOR = "editor"
    APPROVER = "approver"
    VIEWER = "viewer"


ROLE_RANK: dict[str, int] = {
    RoleSlug.VIEWER: 10,
    RoleSlug.APPROVER: 20,
    RoleSlug.EDITOR: 30,
    RoleSlug.ADMIN: 40,
    RoleSlug.OWNER: 50,
}

DEFAULT_WORKSPACE_CATEGORIES = [
    "Artificial Intelligence",
    "Machine Learning",
    "Software Engineering",
    "Web Development",
    "Technology News",
]
