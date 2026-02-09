# Quickstart: Agent + MCP Behavior Layer

**Feature**: 005-agent-mcp-behavior | **Date**: 2026-02-09

## Prerequisites

- Spec-003 (Todo Web App) tasks and task service are operational
- Spec-004 (Chat API & Frontend) chat endpoint, conversation/message persistence are operational
- Backend server running at http://localhost:8000
- Frontend server running at http://localhost:3000
- Valid OPENAI_API_KEY in `backend/.env`
- User account created and JWT token available

## What This Feature Changes

This feature **enhances existing files** — it does NOT create new files. All changes improve the quality of agent behavior, tool validation, error handling, and logging within the existing Spec-004 infrastructure.

### Files Modified

| File | Changes |
|------|---------|
| `backend/app/mcp/todo_mcp.py` | Structured JSON responses, enhanced validation, title/description length limits |
| `backend/app/services/agent_service.py` | Enhanced system prompt, tool invocation logging, log sanitization |
| `backend/app/routes/chat.py` | No changes (already meets requirements) |
| `backend/app/services/chat_service.py` | No changes (already meets requirements) |
| `backend/app/schemas/chat.py` | No changes (already meets requirements) |

## Testing the Enhanced Behavior

### Test 1: Natural Language Task Creation (FR-001, SC-001)
```bash
# Send a natural language task creation request
curl -X POST http://localhost:8000/api/{user_id}/chat \
  -H "Authorization: Bearer {jwt_token}" \
  -H "Content-Type: application/json" \
  -d '{"message": "Add a task called Buy groceries"}'

# Expected: response confirms task creation, tool_calls includes add_task
```

### Test 2: Task Listing (FR-002)
```bash
curl -X POST http://localhost:8000/api/{user_id}/chat \
  -H "Authorization: Bearer {jwt_token}" \
  -H "Content-Type: application/json" \
  -d '{"message": "Show my tasks"}'

# Expected: response lists all tasks with statuses
```

### Test 3: Ambiguous Message (FR-001)
```bash
curl -X POST http://localhost:8000/api/{user_id}/chat \
  -H "Authorization: Bearer {jwt_token}" \
  -H "Content-Type: application/json" \
  -d '{"message": "hello"}'

# Expected: conversational response, tool_calls is empty array
```

### Test 4: Task Not Found (FR-006)
```bash
curl -X POST http://localhost:8000/api/{user_id}/chat \
  -H "Authorization: Bearer {jwt_token}" \
  -H "Content-Type: application/json" \
  -d '{"message": "Complete a task called nonexistent"}'

# Expected: friendly "task not found" message
```

### Test 5: Verify Logging (FR-010)
```bash
# After running any tool-invoking command, check backend logs for:
# [TOOL_CALL] 2026-02-09T12:00:00Z | tool=add_task | input={"title": "Buy groceries"} | output_status=success | duration=150ms
```

### Test 6: User Isolation (FR-003, SC-005)
```bash
# User A creates a task, then User B lists tasks
# User B should see NO tasks from User A
```

## Verification Checklist

- [ ] "Add a task called X" creates the task and confirms
- [ ] "Show my tasks" lists all user's tasks with correct statuses
- [ ] "Mark X as done" toggles completion and confirms
- [ ] "Update X to Y" changes the title and confirms
- [ ] "Delete X" removes the task and confirms
- [ ] "hello" gets a conversational response (no tools called)
- [ ] "delete it" without context asks for clarification
- [ ] Tool calls appear in response `tool_calls` array
- [ ] Backend logs show `[TOOL_CALL]` entries with sanitized inputs
- [ ] Different users see only their own tasks
