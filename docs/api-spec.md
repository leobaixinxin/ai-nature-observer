# API Specification

All endpoints use the `/api/v1` prefix and return JSON.
Business endpoints return `503` with `{"detail":"Database unavailable"}` when PostgreSQL cannot be reached.

## Health

`GET /api/v1/health`

Returns the API status and database connectivity state.

```json
{
  "status": "ok",
  "service": "api",
  "database": "connected"
}
```

Phase 1 adds the plant and observation endpoints below.

## Plants

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/plants` | Create a plant |
| GET | `/plants` | List active plants |
| GET | `/plants?include_archived=true` | List active and archived plants for historical views |
| GET | `/plants/{id}` | Get a plant |
| PATCH | `/plants/{id}` | Update name, species, or description |
| POST | `/plants/{id}/archive` | Soft archive a plant |

Create example:

```json
{"name":"Balcony fern","species":null,"description":"North-facing pot"}
```

## Observations

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/observations` | Create an observation for an active plant |
| GET | `/observations` | List observations, newest first |
| GET | `/observations?plant_id={id}` | List one plant's history |
| GET | `/observations?plant_id={id}&limit=5` | List the five most recent observations for one plant |
| GET | `/observations/{id}` | Get an observation |
| PATCH | `/observations/{id}` | Update observed time, source, or note |

Observation sources are `manual`, `camera`, and `import`. Creating an observation for an unknown or archived plant returns `404`.
The optional `limit` parameter accepts integers from 1 to 100. Without it, the endpoint returns the full matching history.

## Authentication

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/auth/register` | Create an account and sign in |
| POST | `/auth/login` | Sign in |
| POST | `/auth/logout` | End the current session |
| GET | `/auth/me` | Return the signed in user |

Register and login accept `{ "username": "garden_user", "password": "at-least-12-chars" }`. Registration accepts 3–32 letters, numbers, or underscores in the username and a 12–128 character password. A successful register or login response sets the `ano_session` HttpOnly cookie. Business endpoints require that cookie and return `401` when it is missing or expired. Requests for another user's plant, observation, or media return `404`.

The first account registered in local development claims existing Phase 1 plants without an owner. Register that account before exposing a migrated database to other users.

## Images

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/observations/{id}/media` | Upload one image as multipart field `file` |
| GET | `/observations/{id}/media` | List an observation's image metadata |
| GET | `/media/{id}` | Get one image's metadata |
| GET | `/media/{id}/content` | Read the image bytes for preview |
| DELETE | `/media/{id}` | Delete image metadata and file |

Uploads accept JPEG, PNG, and WebP, up to 10 MiB and 20 million pixels. The declared MIME type must match the decoded format. Unsupported types return `415`, oversized files return `413`, and corrupt or mismatched content returns `422`. The API creates a random storage key and does not accept a client path. Every image route checks ownership through the observation's plant before returning data. A successful deletion returns `204`; a missing or inaccessible image returns `404`.

## AI analysis

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/observations/{id}/analyze` | Analyze all uploaded images synchronously |
| GET | `/analyses/{id}` | Read one analysis |
| GET | `/observations/{id}/analyses` | List analysis history, newest first |

The response status is `processing`, `succeeded`, or `failed`. Successful responses include
a validated `result` with observed features, hypotheses, uncertainties, and suggested
actions. Hypothesis confidence scores are model scores and are not calibrated probabilities.
Failed provider calls are persisted with an `error_code` and do not return a successful
result. The provider is selected by the server-only `AI_PROVIDER` setting (`mock` by default,
or `openai` with `OPENAI_API_KEY`).

`AI_WIRE_API` selects `chat_completions` or `responses`. For a cc-switch provider configured
with `wire_api = "responses"`, set `AI_WIRE_API=responses` and point `OPENAI_BASE_URL` to its
active local route.
# Phase 4 reviews

- `POST /api/v1/analyses/{id}/reviews`: body `{ "status": "confirmed|corrected|rejected|unable_to_determine", "label"?: string, "reason"?: string }`. Confirmation requires a label matching a model candidate. Correction requires a label and reason. Rejection requires a reason. A successful request appends a review and returns 201. An analysis that has not succeeded returns 409.
- `GET /api/v1/analyses/{id}/reviews`: all reviews in creation order.
- `GET /api/v1/reviews/stats`: counts by latest review status, number of reviewed analyses and total historical correction events.

All routes require an authenticated account. Analysis ownership follows its observation and plant. Other users receive 404 for analysis review routes.
