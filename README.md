# AI Nature Observer

AI Nature Observer is a production-minded nature observation platform. The MVP starts with plant image observations and separates observed facts, model hypotheses, and human corrections.

## Phase 0

The foundation includes:

- Next.js App Router + TypeScript + Tailwind CSS dashboard.
- FastAPI + Pydantic Settings API.
- PostgreSQL through Docker Compose.
- SQLAlchemy database engine and Alembic migration location, without business tables yet.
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

## Checks

```powershell
pnpm --dir apps/web typecheck
pnpm --dir apps/web lint
pnpm --dir apps/web test
pnpm --dir apps/web build
uv run --project services/api --directory services/api pytest
uv run --project services/api --directory services/api ruff check .
```

## Next phase

Phase 1 should add the initial PostgreSQL schema, Alembic revision, repository/service boundaries, and API integration tests for plants and observations.
