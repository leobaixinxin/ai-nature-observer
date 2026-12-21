# AI Nature Observer

AI Nature Observer is a production-minded nature observation platform. The MVP starts with plant image observations and separates observed facts, model hypotheses, and human corrections.

## Phases 1 and 2

The current implementation includes:

- Next.js App Router + TypeScript + Tailwind CSS dashboard.
- FastAPI + Pydantic Settings API.
- PostgreSQL through Docker Compose.
- SQLAlchemy models and an Alembic migration for plants, observations, media assets, AI analyses, and human reviews.
- Plant and observation CRUD APIs with repository and service layers.
- Plant management, plant detail with recent history, and observation recording pages connected to the FastAPI API.
- Account login, private image uploads, and observation detail previews.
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
Create an account from the sign in page before using plants or observations. On a local Phase 1 database, the first account claims existing plants. Image files are stored under `var/media` by default; this directory is excluded from Git. Set `MEDIA_STORAGE_DIR` to choose a different private directory.
Signed-in pages show the current username and a sign-out control in their header.
To upload an image, open **Add observation and image** on the dashboard, select a plant and an image, then save. Existing observations have an **Upload image / View observation** link for adding more images.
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

Phase 3 adds multimodal image analysis with a provider abstraction and structured outputs.
