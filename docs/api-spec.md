# API Specification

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

Business endpoints are intentionally not defined in Phase 0.
