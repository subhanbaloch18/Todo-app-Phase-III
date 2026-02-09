# Tasks: Production Hardening + Reliability Layer

**Input**: Design documents from `/specs/006-production-hardening/`
**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/error-response.md

**Tests**: Not explicitly requested — manual verification tasks in Phase 7.

**Organization**: Tasks are grouped by user story. This feature modifies 4 existing files + creates 1 new schema file. Tool invocation logging (FR-004) is already done from Spec-005 — skipped.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

- **Backend**: `backend/app/` (existing FastAPI application)
- **Main app**: `backend/app/main.py`
- **Config**: `backend/app/config.py`
- **Chat route**: `backend/app/routes/chat.py`
- **Error schema**: `backend/app/schemas/error.py` (NEW)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create the error response schema and production configuration settings that all subsequent phases depend on.

- [x] T001 Create `backend/app/schemas/error.py` with `ErrorResponse` Pydantic model containing three fields: `status_code: int`, `error: str`, `message: str`. This schema is used by all exception handlers.
- [x] T002 [P] Add three new settings to `backend/app/config.py` in the Settings class: `debug: bool = False` (from env `DEBUG`), `log_level: str = "INFO"` (from env `LOG_LEVEL`), `rate_limit_chat: str = "30/minute"` (from env `RATE_LIMIT_CHAT`). Use `os.getenv()` with defaults matching production-safe values.
- [x] T003 [P] Add `DEBUG=false`, `LOG_LEVEL=INFO`, and `RATE_LIMIT_CHAT=30/minute` to `backend/.env` file (append to existing variables).

**Checkpoint**: ErrorResponse schema and production config settings ready — exception handlers can reference them.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Configure Python logging system at application startup — required before any logging tasks.

- [x] T004 Add logging configuration in the `lifespan` startup section of `backend/app/main.py`: import `logging`, set root logger level from `settings.log_level` (convert string to `logging.getLevelName()`), configure `logging.basicConfig(level=level, format="%(message)s")`. When `settings.debug` is `True`, force level to `DEBUG`.

**Checkpoint**: Python logging configured at startup — all subsequent logging calls will respect the configured level.

---

## Phase 3: User Story 1 — Consistent Error Responses (Priority: P1) MVP

**Goal**: All error responses follow the `{status_code, error, message}` format. No raw exceptions reach users.

**Independent Test**: Trigger 400, 401, 403, 404, 500 errors and verify every response body matches `{"status_code": N, "error": "type", "message": "..."}`.

### Implementation for User Story 1

- [x] T005 [US1] Create a helper function `error_type_from_status(status_code: int) -> str` at the top of `backend/app/main.py` that maps HTTP status codes to error type strings: 400→`validation_error`, 401→`unauthorized`, 403→`forbidden`, 404→`not_found`, 429→`rate_limited`, 500→`internal_error`, 503→`service_unavailable`, default→`error`.
- [x] T006 [US1] Add `RequestValidationError` exception handler in `backend/app/main.py`: import `RequestValidationError` from `fastapi.exceptions`, register `@app.exception_handler(RequestValidationError)`. Extract first error message from `exc.errors()`, return `JSONResponse(status_code=400, content={"status_code": 400, "error": "validation_error", "message": f"Invalid input: {first_error}"})`.
- [x] T007 [US1] Add `HTTPException` exception handler in `backend/app/main.py`: register `@app.exception_handler(HTTPException)`. Return `JSONResponse(status_code=exc.status_code, content={"status_code": exc.status_code, "error": error_type_from_status(exc.status_code), "message": exc.detail})`.
- [x] T008 [US1] Replace the existing `RateLimitExceeded` handler in `backend/app/main.py`: remove `app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)` and replace with custom handler that returns `JSONResponse(status_code=429, content={"status_code": 429, "error": "rate_limited", "message": "Rate limit exceeded. Please try again later."})`.
- [x] T009 [US1] Add generic `Exception` catch-all handler in `backend/app/main.py`: register `@app.exception_handler(Exception)`. Log the actual exception at ERROR level with `logger.error("[ERROR] %s | %s: %s", timestamp, type(exc).__name__, str(exc))`. Return `JSONResponse(status_code=500, content={"status_code": 500, "error": "internal_error", "message": "An internal error occurred. Please try again later."})`. Import `JSONResponse` from `starlette.responses` and `logging`, `datetime`.

**Checkpoint**: All error responses now follow the structured format. Test by sending invalid input (400), bad token (401), wrong user (403), missing resource (404), and confirming each response matches the contract.

---

## Phase 4: User Story 2 — Structured Request Logging (Priority: P2)

**Goal**: Every request generates a structured log entry with method, path, status, and duration.

**Independent Test**: Send several requests (GET, POST, one that errors), inspect server logs, verify each has `[REQUEST]` entry with all required fields.

### Implementation for User Story 2

- [x] T010 [US2] Add request logging middleware in `backend/app/main.py`: add `import time` at top, then define `@app.middleware("http")` async function that captures `start_time = time.time()`, awaits the response, calculates `duration_ms = (time.time() - start_time) * 1000`, and logs `logger.info("[REQUEST] %s | %s %s | %s | %.0fms", timestamp, request.method, request.url.path, response.status_code, duration_ms)`. Place the middleware registration AFTER the exception handlers so it wraps all requests.

**Checkpoint**: Every request (success and failure) has a `[REQUEST]` log entry. Tool invocation logging already exists from Spec-005 (no changes needed for FR-004).

---

## Phase 5: User Story 3 — Rate Limiting for Chat (Priority: P3)

**Goal**: Chat endpoint enforces 30 requests/minute per user based on JWT identity.

**Independent Test**: Send 31 chat requests in quick succession from the same user and verify the 31st returns 429 with structured error format.

### Implementation for User Story 3

- [x] T011 [US3] Create a `get_user_from_jwt(request: Request) -> str` function in `backend/app/main.py` that extracts the user_id from the JWT `Authorization: Bearer <token>` header. Use `jose.jwt.decode` with `settings.jwt_secret` and `settings.jwt_algorithm` to decode. Return `payload.get("sub", get_remote_address(request))`. On any decode failure, fall back to `get_remote_address(request)`. Import `jwt` from `jose`.
- [x] T012 [US3] Update the `Limiter` initialization in `backend/app/main.py`: change `limiter = Limiter(key_func=get_remote_address)` to `limiter = Limiter(key_func=get_user_from_jwt)` so all default rate limits use per-user identification.
- [x] T013 [US3] Add rate limit decorator to the chat endpoint in `backend/app/routes/chat.py`: import `Limiter` and `Request`, add `request: Request` parameter to `send_chat_message` if not already present, add `@limiter.limit(settings.rate_limit_chat)` decorator above the function. Import `settings` from `..config` and get the limiter from `request.app.state.limiter`.

**Checkpoint**: Chat endpoint returns 429 after 30 requests/minute from the same user. Auth endpoints keep their existing IP-based limits.

---

## Phase 6: User Story 4 — Production Mode & Restart Resilience (Priority: P4)

**Goal**: Production mode disables debug features. Server restart preserves all data.

**Independent Test**: Set `DEBUG=false`, restart server, verify `/docs` is disabled and debug logs are suppressed. Create conversation, restart, continue chatting with full context.

### Implementation for User Story 4

- [x] T014 [US4] Conditionally disable FastAPI docs in `backend/app/main.py`: when creating the `FastAPI(...)` app instance, pass `docs_url="/docs" if settings.debug else None` and `redoc_url="/redoc" if settings.debug else None`.
- [x] T015 [US4] Verify stateless architecture — audit `backend/app/main.py`, `backend/app/services/agent_service.py`, and `backend/app/services/chat_service.py` for any module-level mutable state (dicts, lists, caches). Confirm the only in-memory state is the rate limiter counters (acceptable per spec assumptions). Document findings as a comment at the top of main.py.

**Checkpoint**: Production mode hides docs, suppresses debug logs. Restart loses zero data (only rate limiter counters reset, which is acceptable).

---

## Phase 7: Polish & Verification

**Purpose**: Final verification across all user stories

- [x] T016 Verify error format consistency — trigger 400 (malformed JSON), 401 (bad token), 403 (wrong user), 404 (missing task), 429 (rate limit), 500 (force error) and confirm all match `{status_code, error, message}` format
- [x] T017 [P] Verify request logging — send 3 requests (success, 4xx, 5xx) and confirm each produces a `[REQUEST]` log entry with timestamp, method, path, status, duration
- [x] T018 [P] Verify rate limiting — send 31 chat requests from same user within 1 minute and confirm 31st returns structured 429
- [x] T019 [P] Verify restart resilience — create conversation with messages, restart server, continue conversation, confirm AI has full context
- [x] T020 Verify production mode — set `DEBUG=false`, restart, confirm `/docs` returns 404 and no DEBUG-level log output appears

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on T002 (config settings for log_level)
- **US1 (Phase 3)**: Depends on T001 (ErrorResponse schema) and T004 (logging setup)
- **US2 (Phase 4)**: Depends on T004 (logging setup)
- **US3 (Phase 5)**: Depends on T002 (config for rate_limit_chat)
- **US4 (Phase 6)**: Depends on T002 (config for debug flag)
- **Polish (Phase 7)**: Depends on all prior phases

### User Story Dependencies

- **US1 (P1)**: Depends on Phase 1+2. No dependency on other stories.
- **US2 (P2)**: Depends on Phase 2 only. Independent of US1.
- **US3 (P3)**: Depends on Phase 1 only (for config). Independent of US1/US2.
- **US4 (P4)**: Depends on Phase 1 only (for config). Independent of US1/US2/US3.

### Parallel Opportunities

- **T002 + T003**: Different files (config.py vs .env)
- **T001 + T002 + T003**: All Setup phase tasks are independent
- **US2 + US3 + US4**: Can run in parallel after their prerequisites complete
- **T017 + T018 + T019**: Independent verification tasks

---

## Parallel Example: Setup Phase

```bash
# Launch all setup tasks together (different files, no dependencies):
Task T001: "Create ErrorResponse schema in backend/app/schemas/error.py"
Task T002: "Add settings to backend/app/config.py"
Task T003: "Add env vars to backend/.env"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T003) — schema + config + env
2. Complete Phase 2: Foundational (T004) — logging config
3. Complete Phase 3: US1 (T005-T009) — exception handlers
4. **STOP and VALIDATE**: Trigger all error types and verify structured format
5. If working → MVP is deliverable (all errors are consistent)

### Incremental Delivery

1. Phase 1+2 (Setup + Foundation) → Infrastructure ready
2. Phase 3 (US1: Error Responses) → Test independently → MVP!
3. Phase 4 (US2: Request Logging) → Test independently
4. Phase 5 (US3: Rate Limiting) → Test independently
5. Phase 6 (US4: Production Mode) → Test independently
6. Phase 7 (Polish + Verification) → All edge cases confirmed

### File Change Summary

| File | Tasks | Changes |
|------|-------|---------|
| `backend/app/schemas/error.py` | T001 | NEW: ErrorResponse Pydantic model |
| `backend/app/config.py` | T002 | Add debug, log_level, rate_limit_chat settings |
| `backend/.env` | T003 | Add DEBUG, LOG_LEVEL, RATE_LIMIT_CHAT |
| `backend/app/main.py` | T004-T012, T014-T015 | Logging config, exception handlers, middleware, rate limiter, docs toggle |
| `backend/app/routes/chat.py` | T013 | Add rate limit decorator |

---

## Notes

- Tool invocation logging (FR-004) is already implemented in Spec-005 — NOT duplicated here
- Rate limiter uses in-memory state (resets on restart) — acceptable per spec assumptions
- slowapi is already installed — no new pip dependencies needed
- 20 tasks across 7 phases
- [P] tasks = different files or independent operations
- [Story] label maps task to specific user story for traceability
