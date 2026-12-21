# AI Nature Observer

AI Nature Observer is a production-minded nature observation platform. The MVP starts with plant image observations and separates observed facts, model hypotheses, and human corrections.

## Phase 1

The current implementation includes:

- Next.js App Router + TypeScript + Tailwind CSS dashboard.
- FastAPI + Pydantic Settings API.
- PostgreSQL through Docker Compose.
- SQLAlchemy models and an Alembic migration for plants, observations, media assets, AI analyses, and human reviews.
- Plant and observation CRUD APIs with repository and service layers.
- Plant management, plant detail with recent history, and observation recording pages connected to the FastAPI API.
- Frontend type checking, linting, and Vitest configuration.
- Backend pytest and Ruff configuration.
- GitHub Actions checks for frontend and backend.

The [Phase 0 acceptance record](docs/phase-0-acceptance.md) lists the commands and observed results.

## Prerequisites

- Node.js 18.18+
- pnpm 10+
- Python 3.12+
- uv
- Docker Desktop with Compose

## Setup

```powershell
Copy-Item .env.example .env
pnpm install
uv sync --project services/api --dev
docker compose up -d postgres
uv run --project services/api --directory services/api alembic -c alembic.ini upgrade head
```

If `python` still points to an older interpreter on Windows, use `py -3.12` or configure `uv` with Python 3.12. The API package itself declares `requires-python = ">=3.12"`.

## Run locally

Terminal 1:

```powershell
uv run --project services/api --directory services/api uvicorn app.main:app --reload
```

Terminal 2:

```powershell
pnpm --dir apps/web dev
```

Open `http://localhost:3000`. The API health endpoint is `http://localhost:8000/api/v1/health`.
The dashboard loads observation counts from the API on the Next.js server. Set `API_INTERNAL_BASE_URL` to an address that the Next.js server can reach; local Windows development uses `http://127.0.0.1:8000`.
The PostgreSQL container uses `restart: unless-stopped` so it returns after Docker Desktop restarts. If the API reports `Database unavailable`, check `docker compose ps` and start the database with `docker compose up -d postgres`.

## Checks

```powershell
pnpm --dir apps/web typecheck
pnpm --dir apps/web lint
pnpm --dir apps/web test
pnpm --dir apps/web build
uv run --project services/api --directory services/api pytest
uv run --project services/api --directory services/api ruff check .
```

The default backend test run uses SQLite and skips the PostgreSQL integration test when
`TEST_DATABASE_URL` is unset. To run it against a local PostgreSQL server, set
`TEST_DATABASE_URL` to a PostgreSQL connection URL, then run:

```powershell
uv run --project services/api --directory services/api pytest -m postgres
```

The test account needs permission to create schemas. The test creates a uniquely named
schema, applies the Alembic migration twice, exercises the API against PostgreSQL, and
removes the schema afterward. GitHub Actions runs this test with its own PostgreSQL service.

## Next phase

Phase 2 should add image upload validation, storage, media metadata, and observation detail previews.
