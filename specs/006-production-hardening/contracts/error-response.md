# Error Response Contract: Production Hardening

**Feature**: 006-production-hardening | **Date**: 2026-02-09

## Standardized Error Response Format

All error responses MUST follow this format:

```json
{
  "status_code": 400,
  "error": "validation_error",
  "message": "Title cannot be empty"
}
```

## Error Response Schema (Pydantic)

```python
class ErrorResponse(BaseModel):
    status_code: int
    error: str
    message: str
```

## Exception Handler Contracts

### 1. RequestValidationError → 400

**Trigger**: Pydantic validation failure on request body/params

**Response**:
```json
{
  "status_code": 400,
  "error": "validation_error",
  "message": "Invalid input: [first validation error message]"
}
```

### 2. HTTPException → Preserve status code

**Trigger**: Any `raise HTTPException(...)` in route handlers

**Response**:
```json
{
  "status_code": 404,
  "error": "not_found",
  "message": "Task not found"
}
```

**Error type mapping**:
| Status Code | Error Type |
|-------------|-----------|
| 400 | `validation_error` |
| 401 | `unauthorized` |
| 403 | `forbidden` |
| 404 | `not_found` |
| 429 | `rate_limited` |
| 500 | `internal_error` |
| 503 | `service_unavailable` |
| Other | `error` |

### 3. RateLimitExceeded → 429

**Trigger**: slowapi rate limit exceeded

**Response**:
```json
{
  "status_code": 429,
  "error": "rate_limited",
  "message": "Rate limit exceeded. Please try again later."
}
```

### 4. Generic Exception → 500

**Trigger**: Any uncaught exception

**Response**:
```json
{
  "status_code": 500,
  "error": "internal_error",
  "message": "An internal error occurred. Please try again later."
}
```

**Server-side**: Actual exception details logged at ERROR level.

## Request Logging Middleware Contract

Every request MUST generate a log entry:

```
[REQUEST] 2026-02-09T12:00:00Z | GET /api/tasks | 200 | 45ms
[REQUEST] 2026-02-09T12:00:01Z | POST /api/{user_id}/chat | 503 | 10234ms
[REQUEST] 2026-02-09T12:00:02Z | POST /api/auth/sign-in | 429 | 2ms
```

Format: `[REQUEST] {timestamp} | {method} {path} | {status_code} | {duration_ms}ms`

## Rate Limiting Contract

### Chat endpoint rate limit
- **Endpoint**: `POST /api/{user_id}/chat`
- **Limit**: 30 requests per minute per user
- **Key**: User ID extracted from JWT token (falls back to IP if no JWT)
- **Response on exceed**: 429 with structured error format

### Auth endpoint rate limits (existing — no changes)
- **Sign-up**: 5 per minute per IP
- **Sign-in**: 10 per minute per IP

## Production Configuration Contract

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DEBUG` | `false` | Enable debug mode (verbose logging, detailed errors) |
| `LOG_LEVEL` | `INFO` | Python logging level (DEBUG, INFO, WARNING, ERROR) |
| `RATE_LIMIT_CHAT` | `30/minute` | Chat endpoint rate limit per user |

### Behavior by Mode

| Setting | DEBUG=true | DEBUG=false |
|---------|-----------|-------------|
| Log level | DEBUG | INFO (or LOG_LEVEL value) |
| Error detail | Full error in response | Generic message only |
| FastAPI docs | Enabled (/docs) | Disabled |
