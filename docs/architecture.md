# Architecture

## Phase 0

AI Nature Observer is a monorepo with a Next.js web application, a FastAPI API service, and PostgreSQL as the persistence service.

```text
Browser
  |
  v
Next.js web app  --->  FastAPI REST API  --->  PostgreSQL
```

The browser only talks to the application API. Future model-provider calls remain server-side so API keys are never exposed to the client.

## Boundaries

- `apps/web`: dashboard UI, client-side API boundary, and frontend tests.
- `services/api`: HTTP API, configuration, database connection, and future domain services.
- `packages/contracts`: shared machine-readable contracts when business payloads are introduced.
- `evaluation`: datasets and model evaluation artifacts.
- `docs`: architecture and product decisions.

## Phase 0 decisions

- Docker Compose runs PostgreSQL only; frontend and API run locally for fast development.
- The API exposes `/api/v1/health` as the first operational endpoint.
- No business tables are created until the Phase 1 data model is implemented.
