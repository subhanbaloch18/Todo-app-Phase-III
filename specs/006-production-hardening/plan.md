# Implementation Plan: Production Hardening + Reliability Layer

**Branch**: `006-production-hardening` | **Date**: 2026-02-09 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/006-production-hardening/spec.md`

## Summary

Harden the existing backend for production by adding: (1) global exception handlers that standardize all error responses into a consistent `{status_code, error, message}` JSON format, (2) request logging middleware that logs every request with method/path/status/duration, (3) per-user rate limiting on the chat endpoint using JWT-based user identification, and (4) production configuration settings for debug mode and log levels. This builds on the Spec-005 tool invocation logging already in place.

## Technical Context

**Language/Version**: Python 3.14+ (backend only)
**Primary Dependencies**: FastAPI, slowapi (already installed), Python logging (stdlib)
**Storage**: Neon Serverless PostgreSQL via SQLModel ORM (no schema changes)
**Testing**: Manual verification via curl and log inspection
**Target Platform**: Web application (backend only — no frontend changes)
**Project Type**: Web application (backend enhancement)
**Performance Goals**: 429 responses within 50ms (SC-004), request logging < 5ms overhead
**Constraints**: Stateless backend, no new DB tables, no new API endpoints, no new pip dependencies
**Scale/Scope**: 4 files modified, 1 new file (schemas/error.py)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| # | Principle | Status | Evidence |
|---|-----------|--------|----------|
| 1 | Spec-driven development first | PASS | spec.md with 4 user stories, 14 FRs, 7 SCs created before plan |
| 2 | AI interaction via MCP architecture | PASS | No changes to MCP/agent layer — this spec adds infrastructure around it |
| 3 | Security by design | PASS | Error responses hide internals (FR-002), rate limiting prevents abuse (FR-007) |
| 4 | No manual coding | PASS | All implementation via spec-driven workflow and specialized agents |
| 5 | Clear separation of concerns | PASS | Exception handlers in main.py (infra), no changes to routes/services |
| 6 | Stateless backend | PASS | No in-memory state added; rate limiter uses in-memory counters (acceptable per assumptions) |
| 7 | RESTful API conventions | PASS | Proper HTTP status codes (400/401/403/404/429/500/503) |
| 8 | Agentic Dev Stack workflow | PASS | constitution → spec → plan (this) → tasks → implement |

**Gate result**: ALL PASS — proceed to implementation planning.

## Project Structure

### Documentation (this feature)

```text
specs/006-production-hardening/
├── plan.md                    # This file
├── research.md                # Phase 0: gap analysis and decisions
├── data-model.md              # Phase 1: error types, log format
├── quickstart.md              # Phase 1: testing guide
├── contracts/
│   └── error-response.md      # Phase 1: error format and handler contracts
├── checklists/
│   └── requirements.md        # Spec quality checklist (16/16 PASS)
└── tasks.md                   # Phase 2: (created by /sp.tasks)
```

### Source Code (files modified)

```text
backend/
├── app/
│   ├── main.py                # MODIFY: global exception handlers, request logging middleware, production config
│   ├── config.py              # MODIFY: add debug, log_level, rate_limit_chat settings
│   ├── schemas/
│   │   └── error.py           # NEW: ErrorResponse Pydantic schema
│   └── routes/
│       └── chat.py            # MODIFY: add per-user rate limiting decorator
└── .env                       # MODIFY: add DEBUG, LOG_LEVEL, RATE_LIMIT_CHAT variables
```

**Structure Decision**: 4 existing files modified + 1 new schema file. No structural changes.

## Complexity Tracking

> No Constitution Check violations. No complexity justifications needed.

## Phase 0: Research (completed)

See [research.md](./research.md) for gap analysis and decisions:

| ID | Topic | Decision |
|----|-------|----------|
| R1 | Error format | Flat `{status_code, error, message}` structure |
| R2 | Exception handlers | FastAPI `@app.exception_handler` for each exception type |
| R3 | Request logging | `@app.middleware("http")` with timestamp/method/path/status/duration |
| R4 | Per-user rate limiting | slowapi with custom JWT-based key function |
| R5 | Production config | `debug` and `log_level` settings in config.py |
| R6 | DB failure handling | Caught by generic Exception handler, logged at ERROR |

## Phase 1: Design (completed)

### Data Model
See [data-model.md](./data-model.md):
- **Error Response**: `{status_code, error, message}` — not persisted, API output only
- **Request Log Entry**: Structured log via Python logging — not persisted in DB
- **Error Type Taxonomy**: 7 types mapped to HTTP status codes
- No database schema changes

### Contracts
See [contracts/error-response.md](./contracts/error-response.md):
- 4 exception handler contracts (RequestValidationError, HTTPException, RateLimitExceeded, generic Exception)
- Request logging middleware format: `[REQUEST] timestamp | method path | status | duration`
- Rate limiting contract: 30/min per user on chat, JWT-based key
- Production configuration: DEBUG mode and LOG_LEVEL env vars

### Quickstart
See [quickstart.md](./quickstart.md) for 7 test scenarios.

## Implementation Phases (for /sp.tasks)

### Phase 1: Error Response Schema

1. **T001**: Create `backend/app/schemas/error.py` with `ErrorResponse` Pydantic model containing `status_code: int`, `error: str`, `message: str`

### Phase 2: Production Configuration

2. **T002**: Add `debug: bool`, `log_level: str`, `rate_limit_chat: str` to Settings in `backend/app/config.py`
3. **T003**: Add `DEBUG=false`, `LOG_LEVEL=INFO`, `RATE_LIMIT_CHAT=30/minute` to `backend/.env`

### Phase 3: Global Exception Handlers

4. **T004**: Add `RequestValidationError` handler in `backend/app/main.py` — returns 400 with `{status_code: 400, error: "validation_error", message: first_error_message}`
5. **T005**: Add `HTTPException` handler in `backend/app/main.py` — returns original status code with `{status_code, error: mapped_type, message: detail}` using error type mapping
6. **T006**: Add `RateLimitExceeded` handler in `backend/app/main.py` — replace default slowapi handler with structured `{status_code: 429, error: "rate_limited", message: "Rate limit exceeded..."}`
7. **T007**: Add generic `Exception` handler in `backend/app/main.py` — returns 500 with generic message, logs actual exception at ERROR level

### Phase 4: Request Logging Middleware

8. **T008**: Add `@app.middleware("http")` request logging in `backend/app/main.py` — log `[REQUEST] timestamp | method path | status | duration_ms`
9. **T009**: Configure Python logging in lifespan startup based on `settings.log_level` and `settings.debug`

### Phase 5: Per-User Rate Limiting

10. **T010**: Create `get_user_from_jwt` key function in `backend/app/main.py` that extracts user_id from JWT Authorization header (falls back to IP)
11. **T011**: Add `@limiter.limit(settings.rate_limit_chat)` decorator to `POST /api/{user_id}/chat` in `backend/app/routes/chat.py` using the per-user key function
12. **T012**: Update the limiter in `backend/app/main.py` to use the new `get_user_from_jwt` key function as default

### Phase 6: Production Mode

13. **T013**: Conditionally disable FastAPI `/docs` and `/redoc` when `settings.debug is False` in `backend/app/main.py`

### Phase 7: Verification

14. **T014**: Verify all error responses follow structured format (trigger 400, 401, 403, 404, 429, 500)
15. **T015**: Verify request logging output for normal and error requests
16. **T016**: Verify rate limiting on chat endpoint (30/min per user)
17. **T017**: Verify restart resilience (conversation continues after server restart)

## Agent Coordination

| Phase | Agent | Responsibility |
|-------|-------|---------------|
| 1 | Backend Agent | ErrorResponse schema |
| 2 | Backend Agent | Config settings + .env |
| 3-4 | Backend Agent | Exception handlers + middleware in main.py |
| 5 | Backend Agent | Rate limiting with JWT key function |
| 6 | Backend Agent | Production mode conditionals |
| 7 | Manual | Verification via curl |

**Execution order**: Sequential (1 → 2 → 3 → 4 → 5 → 6 → 7).
Phases 1-2 are prerequisites for Phase 3 (handlers reference ErrorResponse and settings).
Phase 4 (logging) can run in parallel with Phase 5 (rate limiting).

## Risks

1. **Rate limiter key function complexity**: Extracting user_id from JWT in the key function requires token parsing without full dependency injection. Mitigation: Use lightweight `jose.jwt.decode` directly in the key function.
2. **Middleware ordering**: Request logging middleware must execute before exception handlers to capture error responses. Mitigation: Register middleware after exception handlers in FastAPI (middleware executes in reverse registration order).
3. **In-memory rate limiter state loss on restart**: Rate limits reset when server restarts. Mitigation: Acceptable per spec assumptions — users are not permanently blocked.
