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
