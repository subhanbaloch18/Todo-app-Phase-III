# Research: Production Hardening + Reliability Layer

**Feature**: 006-production-hardening | **Date**: 2026-02-09

## Existing Implementation Gap Analysis

### Current State

| Component | File | Current State | Gap |
|-----------|------|---------------|-----|
| Error handling | Routes (auth.py, tasks.py, chat.py) | Per-route HTTPException with `detail` string | No centralized handler, no consistent format |
| Request logging | None | No request logging exists | Need middleware for all requests |
| Tool invocation logging | agent_service.py | `[TOOL_CALL]` logging added in Spec-005 | Already implemented — no gap |
| Rate limiting | auth.py (5/min signup, 10/min signin) | slowapi with `get_remote_address` | Need per-user (JWT-based) rate limiting on chat |
| Production config | config.py | Uses `.env`, `extra: ignore` | Missing DEBUG flag, LOG_LEVEL setting |
| Stateless architecture | All services | Stateless — verified in Spec-004/005 audits | No gap |
| Global exception handler | main.py | Only `RateLimitExceeded` handler | Need handlers for ValidationError, generic Exception, RequestValidationError |

### Error Response Format Audit

Current error responses are inconsistent:
- **auth.py**: `{"detail": "Incorrect email or password"}` — plain string detail
- **tasks.py**: `{"detail": "Task not found"}` — plain string detail
- **chat.py**: `{"detail": "You can only send messages as yourself"}` — plain string detail
- **FastAPI default validation**: `{"detail": [{"loc": [...], "msg": "...", "type": "..."}]}` — array format
- **RateLimitExceeded**: slowapi default handler — may differ from our format

**Problem**: No `error` type field, no consistent structure, no request ID.

## Research Decisions

### R1: Structured Error Response Format

**Options**:
1. `{"detail": "message"}` — FastAPI default (current)
2. `{"error": {"code": 400, "type": "validation_error", "message": "..."}}` — nested object
3. `{"status_code": 400, "error": "validation_error", "message": "..."}` — flat structure

**Decision**: Option 3 — Flat structure. Simple, consistent, easy to parse on frontend.

**Rationale**: Frontend already checks `response.status` for HTTP code. A flat `{error, message}` body is the simplest pattern. Adding `status_code` in the body provides redundancy for logging. No nesting reduces complexity.

### R2: Global Exception Handler Strategy

**Options**:
1. FastAPI `@app.exception_handler` decorators for each exception type
2. Starlette middleware that wraps all requests in try/except
3. Combination: exception handlers for known types + catch-all middleware for unexpected

**Decision**: Option 1 — FastAPI exception handlers. Register handlers for:
- `RequestValidationError` → 400 with validation details
- `HTTPException` → preserve status code, standardize format
- `Exception` → 500 with generic message, log actual error

**Rationale**: FastAPI's built-in exception handler system is the idiomatic approach. It's well-tested and doesn't require middleware overhead. A catch-all `Exception` handler covers unexpected errors.

### R3: Request Logging Approach

**Options**:
1. FastAPI middleware (`@app.middleware("http")`)
2. Starlette `BaseHTTPMiddleware`
3. Custom ASGI middleware

**Decision**: Option 1 — `@app.middleware("http")`. Captures request start time, awaits the response, logs method/path/status/duration.

**Rationale**: Simplest approach. FastAPI middleware gives access to Request and Response objects. Duration is calculated as `time.time() - start`. Uses Python `logging` module for structured output.

### R4: Per-User Rate Limiting

**Options**:
1. slowapi with custom key function extracting user_id from JWT
2. Custom in-memory dict with timestamp tracking
3. slowapi with composite key (IP + user_id)

**Decision**: Option 1 — slowapi with custom key function. Create a `get_user_id_from_request` function that extracts user_id from the JWT Authorization header. Falls back to IP address if no valid JWT.

**Rationale**: slowapi is already installed and configured for auth routes. Extending it with a custom key function is minimal effort. Per-user limiting is more accurate than per-IP for multi-user deployments.

### R5: Production Configuration

**Decision**: Add two new settings to `config.py`:
- `debug: bool` — defaults to `False`, controls debug mode and verbose output
- `log_level: str` — defaults to `"INFO"`, controls Python logging level

Configure logging in `main.py` startup based on these settings. When `debug=False`, set log level to INFO (suppresses DEBUG output). When `debug=True`, set log level to DEBUG.

### R6: Database Connection Failure Handling

**Decision**: The global `Exception` handler (R2) already catches database errors. Additionally, add specific handling in the request logging middleware to ensure connection failures during a request are logged at ERROR level before the 500 response is returned.

**Rationale**: SQLModel/SQLAlchemy raises `OperationalError` or `InterfaceError` for connection failures. These will be caught by the generic `Exception` handler and logged.
