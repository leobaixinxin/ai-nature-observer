# AI Nature Observer

AI Nature Observer is a production-minded nature observation platform. The MVP starts with plant image observations and separates observed facts, model hypotheses, and human corrections.

## Phases 1, 2, and 3

The current implementation includes:

- Next.js App Router + TypeScript + Tailwind CSS dashboard.
- FastAPI + Pydantic Settings API.
- PostgreSQL through Docker Compose.
- SQLAlchemy models and an Alembic migration for plants, observations, media assets, AI analyses, and human reviews.
- Plant and observation CRUD APIs with repository and service layers.
- Plant management, plant detail with recent history, and observation recording pages connected to the FastAPI API.
- Account login, private image uploads, and observation detail previews.
- Server-side multimodal analysis with OpenAI and deterministic Mock providers.
- Validated structured analysis results, explicit failure states, and analysis history APIs.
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

After pulling changes that include a new Alembic revision, run
`uv run --project services/api --directory services/api alembic upgrade head`
before opening the app. A running PostgreSQL container only confirms connectivity;
it does not apply new columns or indexes. Restart the API process after backend
code changes if it was started without `--reload`; a database migration does not
load new routes into an already running process.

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
To upload an image, open **Add observation and image** on the dashboard, select a plant and an image, then save. Existing observations have an **Upload image / View observation** link for adding more images. On the observation page, click **Upload image** and select a file; uploading starts immediately.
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

The default backend test run uses SQLite and skips PostgreSQL integration tests when
`TEST_DATABASE_URL` is unset. Create a separate test database once (adjust the username
if you changed the Compose default), and keep its URL in the ignored root `.env`:

```powershell
docker compose exec -T postgres createdb -U nature_observer nature_observer_test
$testUrlLine = Get-Content .env | Where-Object { $_ -match '^TEST_DATABASE_URL=' } | Select-Object -Last 1
$env:TEST_DATABASE_URL = $testUrlLine.Substring('TEST_DATABASE_URL='.Length)
uv run --project services/api --directory services/api pytest -m postgres
```

Set `TEST_DATABASE_URL` to the dedicated database shown in `.env.example`; never point it
at the development database. The test account needs permission to create schemas. Each
test run creates a unique schema, applies all Alembic migrations twice, checks migration
drift, exercises the API including Phase 4 reviews, and removes the schema afterward.
GitHub Actions runs these tests with its own PostgreSQL service.

## AI provider configuration

The default `AI_PROVIDER=mock` makes local development and automated tests independent of
paid model APIs. Set `AI_PROVIDER=openai` and provide `OPENAI_API_KEY` to use the OpenAI
multimodal provider. The key is read only by the FastAPI service and is never sent to the
browser.

For the cc-switch Codex local route shown in the provider settings, keep cc-switch running
and set these values in the root `.env`:

```env
AI_PROVIDER=openai
AI_MODEL=gpt-6-sol
AI_WIRE_API=responses
OPENAI_BASE_URL=http://127.0.0.1:15721
OPENAI_API_KEY=cc-switch-local
```

The local route applies the active cc-switch provider credentials. Its port can change with
cc-switch settings. The application uses the Responses endpoint in this mode; a provider
configured for Chat Completions should use `AI_WIRE_API=chat_completions` instead.
