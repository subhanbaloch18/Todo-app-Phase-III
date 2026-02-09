# Data Model: Production Hardening + Reliability Layer

**Feature**: 006-production-hardening | **Date**: 2026-02-09

## Key Entities

### Error Response (API Output — Not Persisted)

All error responses from the API follow this consistent format:

| Field | Type | Description |
|-------|------|-------------|
| status_code | integer | HTTP status code (400, 401, 403, 404, 429, 500, 503) |
| error | string | Error type classification (e.g., `validation_error`, `unauthorized`, `forbidden`, `not_found`, `rate_limited`, `internal_error`, `service_unavailable`) |
| message | string | Human-readable error description safe to display to users |

**Note**: No internal details (stack traces, file paths, SQL queries) are ever included in the response body. Actual error details are written to server logs only.

### Request Log Entry (Structured Log — Not Persisted in DB)

Written to stdout/stderr via Python `logging` module:

| Field | Type | Description |
|-------|------|-------------|
| timestamp | ISO 8601 | When the request was received |
| method | string | HTTP method (GET, POST, PUT, DELETE, PATCH) |
| path | string | Request URL path |
| status_code | integer | Response HTTP status code |
| duration_ms | float | Request processing time in milliseconds |
| user_id | string or null | Authenticated user ID (if available, sanitized) |

### Tool Invocation Log Entry (Already Implemented — Spec-005)

Already implemented in `agent_service.py` with `[TOOL_CALL]` format. No changes needed.

## Existing Entities (No Changes)

- **Task**, **Conversation**, **Message**, **User** — all unchanged from prior specs
- No database schema modifications in this spec
- No new tables or migrations required

## Error Type Taxonomy

| HTTP Code | Error Type | When Used |
|-----------|-----------|-----------|
| 400 | `validation_error` | Invalid input, malformed request body, missing required fields |
| 401 | `unauthorized` | Missing JWT, expired JWT, invalid JWT signature |
| 403 | `forbidden` | Valid JWT but accessing another user's resource |
| 404 | `not_found` | Resource (task, conversation) does not exist |
| 429 | `rate_limited` | User exceeded rate limit threshold |
| 500 | `internal_error` | Unexpected server error (DB failure, uncaught exception) |
| 503 | `service_unavailable` | External service down (OpenAI API unavailable) |
