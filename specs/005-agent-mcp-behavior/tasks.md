# Tasks: Agent + MCP Behavior Layer

**Input**: Design documents from `/specs/005-agent-mcp-behavior/`
**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/mcp-tools.md

**Tests**: Not explicitly requested — test tasks are replaced by manual verification tasks in Phase 7.

**Organization**: Tasks are grouped by user story. Since this feature enhances 2 existing files (no new files), all tasks are modifications. The MCP server and agent service already exist from Spec-004.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

- **Backend**: `backend/app/` (existing FastAPI application)
- **MCP Tools**: `backend/app/mcp/todo_mcp.py` (existing MCP server)
- **Agent Service**: `backend/app/services/agent_service.py` (existing agent runner)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create JSON response helpers and configure logging infrastructure

- [x] T001 Add JSON response helper functions (`success_response`, `error_response`) to `backend/app/mcp/todo_mcp.py` — `success_response(message, data)` returns `json.dumps({"status": "success", "message": message, "data": data})`, `error_response(message)` returns `json.dumps({"status": "error", "message": message})`
- [x] T002 [P] Add `import logging` and create module-level logger `logger = logging.getLogger("agent_service")` in `backend/app/services/agent_service.py`
- [x] T003 [P] Add `import json` and `import time` to `backend/app/mcp/todo_mcp.py` (needed for JSON responses) and add `import json` to `backend/app/services/agent_service.py` at module level (move from inside function)

**Checkpoint**: Helper functions and logging infrastructure ready — tool refactoring can begin.

---

## Phase 2: User Story 1 — Natural Language Task Creation (Priority: P1) MVP

**Goal**: Users can create tasks through natural language with structured responses and validation.

**Independent Test**: Send "Add a task called Buy groceries" → verify (a) task created, (b) response is friendly confirmation mentioning "Buy groceries", (c) tool_calls includes add_task with structured JSON output.

### Implementation for User Story 1

- [x] T004 [US1] Refactor `add_task` tool in `backend/app/mcp/todo_mcp.py` — add title validation (must be 1-200 chars, strip whitespace, reject if empty after strip), description validation (max 2000 chars), replace all return strings with `success_response()` / `error_response()` calls per contracts/mcp-tools.md. Success data must include `task_id`, `title`, `description`.
- [x] T005 [US1] Enhance agent system prompt in `backend/app/services/agent_service.py` — replace the existing `instructions` string with the comprehensive system prompt from contracts/mcp-tools.md containing: tool descriptions, 8 behavioral rules (clarification for ambiguous commands, conversational response for non-task messages, sequential multi-operation, task lookup by title before operating by ID), response format guidelines. Keep `user_id` injection via f-string.

**Checkpoint**: Task creation works with structured responses, validation, and enhanced agent behavior.

---

## Phase 3: User Story 2 — Task Listing and Status Visibility (Priority: P2)

**Goal**: Users can view all their tasks with correct statuses through natural language.

**Independent Test**: Create 3 tasks (2 pending, 1 completed), send "Show my tasks" → verify all 3 appear with correct statuses in structured JSON format.

### Implementation for User Story 2

- [x] T006 [US2] Refactor `list_tasks` tool in `backend/app/mcp/todo_mcp.py` — replace plain text formatting with `success_response()` returning `{"tasks": [...], "count": N}` data payload. Each task in array: `{"task_id": str(id), "title": title, "description": description, "completed": bool}`. Empty list case: `success_response("You have no tasks yet. Try adding one!", {"tasks": [], "count": 0})`.

**Checkpoint**: Task listing returns structured JSON with task array and count.

---

## Phase 4: User Story 3 — Task Completion and Modification (Priority: P3)

**Goal**: Users can complete, update, and delete tasks through natural language with structured responses and validation.

**Independent Test**: Create a task, send "Mark Buy groceries as done" → verify status changes. Send "Update Buy groceries to Buy organic groceries" → verify title changes. Send "Delete Buy organic groceries" → verify task removed. Send "Complete nonexistent task" → verify friendly error.

### Implementation for User Story 3

- [x] T007 [P] [US3] Refactor `complete_task` tool in `backend/app/mcp/todo_mcp.py` — replace return strings with `success_response()` / `error_response()`. Success data: `{"task_id": str(id), "title": title, "completed": bool}`. Message: "Task '{title}' marked as completed/incomplete".
- [x] T008 [P] [US3] Refactor `update_task` tool in `backend/app/mcp/todo_mcp.py` — add title length validation (1-200 chars if provided), description length validation (max 2000 chars if provided). Replace return strings with structured JSON. Success data: `{"task_id": str(id), "title": title, "description": description}`.
- [x] T009 [P] [US3] Refactor `delete_task` tool in `backend/app/mcp/todo_mcp.py` — replace return strings with structured JSON. Success data: `{"task_id": str(id), "title": title}`. Error for not-found: `error_response("Task not found or you don't have permission to delete it")`.

**Checkpoint**: All CRUD tools return structured JSON responses with proper validation.

---

## Phase 5: User Story 4 — Stateless Execution and User Isolation (Priority: P4)

**Goal**: System processes each request statelessly with complete user data isolation. Logging provides traceability for all tool invocations.

**Independent Test**: (a) Send message, restart server, send another message in same conversation — verify AI has full context. (b) User A creates task, User B lists tasks — User B sees no User A tasks. (c) Check backend logs for `[TOOL_CALL]` entries with sanitized inputs (no user_id in logs).

### Implementation for User Story 4

- [x] T010 [US4] Add tool invocation logging in `backend/app/services/agent_service.py` — after extracting `tool_calls_list`, iterate and log each with format: `logger.info("[TOOL_CALL] %s | tool=%s | input=%s | output_status=%s", timestamp, tool_name, sanitized_input, output_status)`. Sanitize input by removing `user_id` key from the input dict copy before logging. Extract `output_status` by parsing the output JSON string for `status` field.

**Checkpoint**: All tool invocations are logged with sanitized inputs for debugging and traceability.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Final cleanup and validation across all user stories

- [x] T011 Verify that `add_task` in `todo_mcp.py` has `import json` at the top and all 5 tools consistently use `success_response()` / `error_response()` — no plain string returns remain
- [x] T012 [P] Verify the enhanced system prompt in `agent_service.py` includes all 8 behavioral rules from contracts/mcp-tools.md and the `user_id` is correctly injected via f-string
- [x] T013 [P] Verify logging in `agent_service.py` does not leak `user_id` in log entries — check that sanitization removes `user_id` from input dict before logging

---

## Phase 7: Manual Verification (Edge Cases)

**Purpose**: Verify all edge cases from spec.md are handled correctly

- [ ] T014 Verify ambiguous message handling — send "hello" and confirm no tools are called (tool_calls is empty array), agent responds conversationally *(requires running servers)*
- [ ] T015 Verify task-not-found handling — send "Complete nonexistent task" and confirm friendly error message (not system crash) *(requires running servers)*
- [ ] T016 Verify clarification behavior — send "delete it" without context and confirm agent asks for clarification *(requires running servers)*
- [ ] T017 Verify user isolation — with 2 users, confirm User A cannot see User B's tasks through any sequence of messages *(requires running servers)*
- [ ] T018 Verify tool_calls array — send "Add a task called Test" and confirm response includes `tool_calls` with `add_task` entry containing structured JSON output *(requires running servers)*
- [ ] T019 Verify server restart resilience — send message, restart backend, send follow-up in same conversation, confirm AI has full context from previous messages *(requires running servers)*
- [ ] T020 Run quickstart.md validation — execute all 6 test scenarios from `specs/005-agent-mcp-behavior/quickstart.md` and confirm all pass *(requires running servers)*

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **US1 (Phase 2)**: Depends on T001 (helper functions) and T003 (imports)
- **US2 (Phase 3)**: Depends on T001 (helper functions)
- **US3 (Phase 4)**: Depends on T001 (helper functions)
- **US4 (Phase 5)**: Depends on T002 (logging setup) and T003 (imports)
- **Polish (Phase 6)**: Depends on Phases 2-5 completion
- **Verification (Phase 7)**: Depends on Phase 6 completion

### User Story Dependencies

- **US1 (P1)**: Depends on Phase 1 — includes both tool and prompt changes
- **US2 (P2)**: Depends on Phase 1 — independent of US1 (different tool function)
- **US3 (P3)**: Depends on Phase 1 — independent of US1/US2 (different tool functions)
- **US4 (P4)**: Depends on Phase 1 — independent of US1/US2/US3 (logging only)

### Within Each User Story

- Helper functions (T001) before tool refactoring
- Tool refactoring before verification
- System prompt (T005) can run in parallel with tool refactoring

### Parallel Opportunities

- T002 and T003 can run in parallel (different files / different imports)
- T007, T008, T009 can all run in parallel (different tool functions in same file, but non-overlapping sections)
- US2, US3, US4 can all run in parallel after Phase 1 completes (different functions/files)
- T011, T012, T013 can all run in parallel (verification tasks)
- T014-T019 can all run in parallel (independent manual tests)

---

## Parallel Example: Phase 4 (User Story 3)

```bash
# Launch all US3 tool refactors together (different functions, no dependencies):
Task T007: "Refactor complete_task in backend/app/mcp/todo_mcp.py"
Task T008: "Refactor update_task in backend/app/mcp/todo_mcp.py"
Task T009: "Refactor delete_task in backend/app/mcp/todo_mcp.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T003) — helper functions and imports
2. Complete Phase 2: US1 (T004-T005) — add_task structured response + enhanced prompt
3. **STOP and VALIDATE**: Test "Add a task called Buy groceries" end-to-end
4. If working → MVP is deliverable

### Incremental Delivery

1. Phase 1 (Setup) → Foundation ready
2. Phase 2 (US1: Task Creation) → Test independently → MVP!
3. Phase 3 (US2: Task Listing) → Test independently
4. Phase 4 (US3: Complete/Update/Delete) → Test independently
5. Phase 5 (US4: Logging) → Test independently
6. Phase 6 (Polish) → Final cleanup
7. Phase 7 (Verification) → All edge cases confirmed

### File Change Summary

| File | Tasks | Changes |
|------|-------|---------|
| `backend/app/mcp/todo_mcp.py` | T001, T003, T004, T006, T007, T008, T009 | JSON helpers, imports, all 5 tools refactored |
| `backend/app/services/agent_service.py` | T002, T003, T005, T010 | Logger, imports, system prompt, tool logging |

---

## Notes

- All tasks modify existing files — no new files created
- The MCP server and agent service already work from Spec-004
- This spec focuses on quality hardening: structured responses, validation, logging, error handling
- [P] tasks = different functions or different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Commit after each phase completion
- Total: 20 tasks across 7 phases
