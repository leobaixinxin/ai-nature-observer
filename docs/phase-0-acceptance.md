# Phase 0 acceptance

Verified locally on 2026-12-21 (Windows, Docker Desktop).

| Check | Result |
| --- | --- |
| Next.js development server | Started on port 3000; `GET /` returned 200 and the dashboard heading. |
| Next.js production build | `pnpm --dir apps/web build` passed. |
| FastAPI server | Started on port 8000 using the README command. |
| Health endpoint | `GET /api/v1/health` returned 200 with `status: ok` and `database: connected`. |
| PostgreSQL and Compose | `docker compose up -d postgres` ran; container health was `healthy`; `SELECT 1` returned `1`. |
| Frontend checks | Type check, lint, and one Vitest test passed. |
| Backend checks | Ruff and three pytest tests passed. |
| Secrets | Local `.env` and generated build files are ignored by Git. |

The API reads the repository root `.env` even when started from `services/api`. Run the production build while the development server is stopped because both commands write to `.next`.
The local database URL uses `127.0.0.1`: on this Windows host, resolving `localhost` tried an unavailable IPv6 listener and delayed the first database connection by about five seconds.

This verifies the foundation only. Phase 1 data tables and business APIs have not been implemented.
