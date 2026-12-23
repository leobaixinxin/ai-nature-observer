# Product Decisions

## 2026-12-19: Phase 0 scope

Phase 0 establishes a runnable foundation only. Plant management, image uploads, LLM calls, human review, and evaluation workflows are explicitly deferred to later phases.

## 2026-12-19: Server-side model boundary

The web application calls the FastAPI API rather than a model provider directly. This keeps provider credentials on the server and gives the product one place to validate model outputs, record failures, and apply authorization later.

## 2026-12-19: PostgreSQL through Compose

PostgreSQL runs as a Compose service with a health check and a named volume. The API reads its connection string from environment configuration; no credentials are committed to the repository.

## 2026-12-21: Phase 1 relational model

Plant observations have relational ownership and chronological queries, so Phase 1 uses normalized PostgreSQL tables with UUID keys, explicit foreign keys, and an index on `(plant_id, observed_at)`. This preserves history and leaves the model ready for media, AI analysis, and human review.

## 2026-12-21: Plant archive behavior

Plants are archived with `archived_at` instead of deleted. Archived plants disappear from the default list and cannot receive new observations, while existing observation history remains queryable.

## 2026-12-21: Database outage response

Business requests check out a database connection before querying. If PostgreSQL is unavailable, the API returns `503` with `Database unavailable` instead of an unhandled `500`. Compose restarts the database container after Docker restarts to reduce local development outages.

## 2026-12-21: Dashboard observation count

The dashboard reads observations from the API on each request and displays the actual count. API failures are shown as unavailable rather than zero. The Next.js server uses its own API address because `localhost` can resolve to IPv6 on Windows while the local API listens on IPv4.

## 2026-12-21: Archived plant names in observation history

Observation history includes records belonging to archived plants. The history page requests both active and archived plants so names remain visible, while the new observation form filters archived plants out. The default plant list continues to show active plants only.

## 2026-12-21: Plant detail and recent history

The plant list links to a detail page that shows the plant's stored fields and its five most recent observations. The API limits the query in PostgreSQL so the page does not load the full history to display five entries. Archived plants remain accessible through historical observation links, and their detail page does not offer a new observation action.

## 2026-12-21: PostgreSQL integration test isolation

PostgreSQL integration tests create a unique temporary schema within the configured test database. Alembic migrates that schema, and FastAPI requests use its search path. This checks the deployed database structure and API behavior while keeping existing development data separate; the schema is dropped after the test, including when an assertion fails.

## 2026-12-21: Phase 2 account ownership

Image access needs a user identity, so Phase 2 adds local username and password registration, server stored sessions, and ownership on plants. Observation and media ownership follows the plant relationship, which avoids duplicate owner fields that could disagree. The first registered account in development claims unowned Phase 1 plants; production does not claim legacy data automatically. Passwords use salted PBKDF2 and session cookies are HttpOnly, SameSite Strict, and Secure in production.

The observation form accepts an optional image so the upload entry point is visible before a record exists. The client creates the observation first because media belongs to an observation. If upload fails, it keeps the observation and shows a link to its detail page for retry.

On an existing observation, the **Upload image** button opens the file picker and uploads the selected image immediately. The button shows progress and the same file can be selected again after a failed upload. This keeps adding an image to one user action while preserving explicit feedback for failures.

## 2026-12-21: Private local image storage

The API stores validated original images in a private directory using generated names. The database stores metadata and the storage key, and the content route checks ownership before opening a file. Upload writes the file before committing metadata and removes it if the database write fails. Delete commits the row removal before unlinking the file, avoiding a record that points to a missing file if cleanup fails. A failed cleanup is reported explicitly and logged so it can be reconciled.

## 2026-12-21: Phase 3 provider and result handling

Analysis runs through a server-side provider interface so the browser never receives an AI
API key and tests can use a deterministic mock. The service writes `processing` before the
provider call, validates returned JSON with Pydantic, and then writes either `succeeded` or
`failed`. This preserves an auditable call record and prevents malformed model output from
being presented as a successful observation.

## 2026-12-22: cc-switch Responses route for local analysis

The selected cc-switch supplier speaks the Responses API. The backend therefore supports
both Responses and Chat Completions wire formats, selected by environment configuration.
Local development targets cc-switch's active localhost route so cc-switch supplies the
upstream credential; the app keeps only a local placeholder Bearer value. Direct calls to
the supplier address returned `INVALID_API_KEY` with the app's prior key, while the local
route completed a schema-valid image analysis. This dependency on the running cc-switch
process is limited to this local configuration.

## 2026-12-22: Phase 4 human review

An analysis remains an immutable model hypothesis. Its `observed_features` are model descriptions of visible image evidence, not verified facts. `hypotheses` are candidate identifications, and `confidence_score` is an uncalibrated model score. Review decisions are appended to `human_reviews` with the reviewer, time, status, optional reason and a separate human label. Confirmation must select a model candidate; correction takes a human label and reason. Rejection needs a reason. Unable to determine records an explicit abstention. A later decision adds another row and never changes the analysis or earlier reviews.

Review counts use the latest decision per analysis. `correction_events` counts all corrections, including ones superseded by a later review. This makes current workload and historical correction activity separately visible. The observation detail compares each human conclusion with the original model candidates and shows its full review history.
