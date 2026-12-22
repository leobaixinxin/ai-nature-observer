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

## Phase 2

The API authenticates a browser session using a server stored token digest and an HttpOnly cookie. Plants belong to a user; observations and media inherit that ownership through their plant. Every plant, observation, and media query filters by the authenticated user. The Next.js server forwards the browser cookie when rendering detail pages.

Uploaded images are decoded and validated by the API, then stored in a private local directory. PostgreSQL stores media metadata and a generated storage key. Image bytes are served only through an authenticated API route after ownership is checked. The browser never receives a filesystem path.

## Phase 3

The observation analysis route calls `AnalysisService`, which loads owned image bytes from
private storage, builds the versioned prompt, and invokes the configured `AIProvider`.
`OpenAIProvider` and `MockProvider` share the same interface. The service validates provider
content with the Pydantic observation schema before saving `AIAnalysis`; failed calls remain
queryable with an explicit failure status and code.
