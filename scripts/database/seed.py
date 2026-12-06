#!/usr/bin/env python3
"""Seed reference data and optionally create an initial superuser.

Usage:
    python scripts/database/seed.py
    SEED_ADMIN_EMAIL=admin@example.com SEED_ADMIN_PASSWORD=... python scripts/database/seed.py
"""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
API_ROOT = REPO_ROOT / "apps" / "api"
if not (API_ROOT / "app").exists() and (REPO_ROOT / "app").exists():
    # Inside the container the API package is copied to /app.
    API_ROOT = REPO_ROOT
sys.path.insert(0, str(API_ROOT))

from sqlalchemy import select  # noqa: E402

from app.core.bootstrap import provision_workspace, seed_reference_data  # noqa: E402
from app.core.database import get_session_factory  # noqa: E402
from app.core.logging import configure_logging, get_logger  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.modules.users.models import User  # noqa: E402

logger = get_logger(__name__)


async def main() -> None:
    configure_logging()
    async with get_session_factory()() as session:
        await seed_reference_data(session, commit=False)
        email = os.getenv("SEED_ADMIN_EMAIL", "").strip().lower()
        password = os.getenv("SEED_ADMIN_PASSWORD", "")
        if email and password:
            existing = (await session.execute(select(User).where(User.email == email))).scalar_one_or_none()
            if existing is None:
                user = User(
                    email=email,
                    hashed_password=hash_password(password),
                    full_name=os.getenv("SEED_ADMIN_NAME", "TrendPilot Admin"),
                    is_verified=True,
                    is_superuser=True,
                )
                session.add(user)
                await session.flush()
                await provision_workspace(session, owner=user, name="TrendPilot Admin Workspace", commit=False)
                logger.info("seed_admin_created", extra={"event": "seed_admin_created", "email": email})
            else:
                logger.info("seed_admin_exists", extra={"event": "seed_admin_exists", "email": email})
        await session.commit()
    logger.info("seed_complete", extra={"event": "seed_complete"})


if __name__ == "__main__":
    asyncio.run(main())
