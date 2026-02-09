# Quickstart: Production Hardening + Reliability Layer

**Feature**: 006-production-hardening | **Date**: 2026-02-09

## Prerequisites

- Backend server running at http://localhost:8000
- User account created with valid JWT token
- All prior specs (003, 004, 005) implemented

## What This Feature Changes

### Files Modified

| File | Changes |
|------|---------|
| `backend/app/main.py` | Global exception handlers, request logging middleware, production config |
| `backend/app/config.py` | Add `debug`, `log_level`, `rate_limit_chat` settings |
| `backend/app/routes/chat.py` | Add per-user rate limiting decorator |
| `backend/app/schemas/error.py` | NEW: ErrorResponse Pydantic schema |

### Files NOT Modified

| File | Reason |
|------|--------|
| `backend/app/services/agent_service.py` | Tool logging already implemented in Spec-005 |
| `backend/app/mcp/todo_mcp.py` | Structured responses already implemented in Spec-005 |
| `backend/app/routes/tasks.py` | Error format handled by global exception handlers |
| `backend/app/routes/auth.py` | Rate limiting already exists, errors handled globally |

## Testing

### Test 1: Structured Error Response — Validation (FR-001)
```bash
# Send invalid request (empty message)
curl -X POST http://localhost:8000/api/{user_id}/chat \
  -H "Authorization: Bearer {jwt_token}" \
  -H "Content-Type: application/json" \
  -d '{"message": ""}'

# Expected: {"status_code": 400, "error": "validation_error", "message": "..."}
```

### Test 2: Structured Error Response — 401 (FR-001)
```bash
# Send request with invalid token
curl -X POST http://localhost:8000/api/{user_id}/chat \
  -H "Authorization: Bearer invalidtoken" \
  -H "Content-Type: application/json" \
  -d '{"message": "hello"}'

# Expected: {"status_code": 401, "error": "unauthorized", "message": "..."}
```

### Test 3: Structured Error Response — 500 (FR-002)
```bash
# Trigger a server error (e.g., disconnect DB and send request)
# Expected: {"status_code": 500, "error": "internal_error", "message": "An internal error occurred..."}
# NOT: stack trace or SQL query in response
```

### Test 4: Request Logging (FR-003)
```bash
# Send any request, then check server logs
# Expected log entry: [REQUEST] 2026-02-09T12:00:00Z | POST /api/{user_id}/chat | 200 | 1234ms
```

### Test 5: Rate Limiting — Chat (FR-007, FR-008)
```bash
# Send 31 chat requests within 1 minute
# Expected: First 30 succeed, 31st returns:
# {"status_code": 429, "error": "rate_limited", "message": "Rate limit exceeded..."}
```

### Test 6: Production Mode (FR-006, FR-011)
```bash
# Set DEBUG=false and LOG_LEVEL=INFO in .env, restart server
# Expected: No debug-level log output, /docs endpoint disabled
```

### Test 7: Restart Resilience (FR-010)
```bash
# Create conversation, send messages, restart server, continue conversation
# Expected: AI has full context from before restart
```

## Verification Checklist

- [ ] All error responses follow `{status_code, error, message}` format
- [ ] 500 errors never expose internal details
- [ ] Every request has a log entry with method/path/status/duration
- [ ] Chat endpoint has 30/min per-user rate limit
- [ ] Rate limit returns 429 with structured error
- [ ] DEBUG=false suppresses debug logs
- [ ] Server restart loses zero data
- [ ] Malformed JSON request returns 400 (not 500)
