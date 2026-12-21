# Architecture

## Phase 1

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
- `services/api`: HTTP API, configuration, SQLAlchemy models, Alembic migrations, repositories, and domain services.
- `packages/contracts`: shared machine-readable contracts when business payloads are introduced.
- `evaluation`: datasets and model evaluation artifacts.
- `docs`: architecture and product decisions.

## Phase 1 decisions

- Docker Compose runs PostgreSQL only; frontend and API run locally for fast development.
- The API exposes `/api/v1/health`, plant CRUD, and observation CRUD.
- PostgreSQL is accessed through SQLAlchemy `Session` dependency injection.
- Plant archive is a soft state; observation history is retained.
- The browser calls the API through `apps/web/lib/api-client.ts`; it never calls PostgreSQL directly.
