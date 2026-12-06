# Technology Stack

| Layer | Technology | Purpose |
| --- | --- | --- |
| Language | Python 3.12 | Backend runtime |
| API | FastAPI | HTTP API, OpenAPI, dependency injection |
| Validation | Pydantic v2 / pydantic-settings | Schemas and typed configuration |
| ORM | SQLAlchemy 2.0 async | Async persistence |
| Database | PostgreSQL 16 | Primary datastore (`asyncpg`) |
| Migrations | Alembic | Versioned schema changes |
| Cache / queue | Redis 7 | Rate limiting, Celery broker and results |
| Workers | Celery + beat | Scheduled and asynchronous jobs |
| HTTP client | HTTPX | External HTTP with timeouts |
| Auth | PyJWT + Argon2 | JWT access/refresh, password hashing |
| Crypto | cryptography (Fernet) | Encrypted integration credentials |
| AI | google-genai | Gemini text, structured and image generation |
| Media | Pillow + ReportLab | Image handling and carousel PDFs |
| Object storage | boto3 | S3-compatible storage |
| Feeds | feedparser + BeautifulSoup | RSS/HTML parsing |
| Frontend | Next.js 16 + React 19 + Tailwind | Dashboard |
| Containers | Docker / Compose | Local and production deployment |
| Proxy | Nginx | TLS-ready reverse proxy |
| Testing | pytest, pytest-asyncio, httpx | Unit and API tests |
| Quality | ruff, mypy | Lint and type checking |
