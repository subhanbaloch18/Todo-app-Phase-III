# Implementation Plan: Agent + MCP Behavior Layer

**Branch**: `005-agent-mcp-behavior` | **Date**: 2026-02-09 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/005-agent-mcp-behavior/spec.md`

## Summary

Harden the existing AI agent + MCP tool stack to meet production-quality behavior requirements: structured JSON tool responses, enhanced system prompt for 90%+ intent recognition, input validation with length limits, centralized tool invocation logging, and standardized error handling. This feature builds on the Spec-004 infrastructure (MCP server, AgentService, chat routes) — no new files are created, only targeted improvements to existing code.

## Technical Context

**Language/Version**: Python 3.14+ (backend)
**Primary Dependencies**: FastAPI, openai-agents, mcp, SQLModel (all already installed)
**Storage**: Neon Serverless PostgreSQL via SQLModel ORM (no schema changes)
**Testing**: Manual verification via chat UI and curl
**Target Platform**: Web application (backend only — no frontend changes)
**Project Type**: Web application (backend enhancement)
**Performance Goals**: 90%+ intent recognition accuracy (SC-001), all edge cases produce friendly messages (SC-003)
**Constraints**: Stateless backend, no new DB tables, no new API endpoints
**Scale/Scope**: Enhancement of 2 existing files (todo_mcp.py, agent_service.py)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| # | Principle | Status | Evidence |
|---|-----------|--------|----------|
| 1 | Spec-driven development first | PASS | spec.md with 4 user stories, 12 FRs, 7 SCs created before plan |
| 2 | AI interaction via MCP architecture | PASS | All task operations through MCP tools invoked by agent |
| 3 | Security by design | PASS | user_id from JWT, user isolation enforced in every tool, no user_id in logs |
| 4 | No manual coding | PASS | All implementation via spec-driven workflow and specialized agents |
| 5 | Clear separation of concerns | PASS | MCP tools (data access), AgentService (AI orchestration), chat route (HTTP layer) — each unchanged |
| 6 | Stateless backend | PASS | No in-memory state added; agent context reconstructed per request |
| 7 | RESTful API conventions | PASS | No API changes; existing endpoints already compliant |
| 8 | Agentic Dev Stack workflow | PASS | constitution → spec → plan (this) → tasks → implement |

**Gate result**: ALL PASS — proceed to implementation planning.

## Project Structure

### Documentation (this feature)

```text
specs/005-agent-mcp-behavior/
├── plan.md                    # This file
├── research.md                # Phase 0: gap analysis and decisions
├── data-model.md              # Phase 1: entity definitions (no DB changes)
├── quickstart.md              # Phase 1: testing guide
├── contracts/
│   └── mcp-tools.md           # Phase 1: tool contracts and system prompt
├── checklists/
│   └── requirements.md        # Spec quality checklist (16/16 PASS)
└── tasks.md                   # Phase 2: (created by /sp.tasks)
```

### Source Code (files modified)

```text
backend/
├── app/
│   ├── mcp/
│   │   └── todo_mcp.py        # MODIFY: structured JSON responses, enhanced validation
│   └── services/
│       └── agent_service.py   # MODIFY: enhanced system prompt, tool invocation logging
```

**Structure Decision**: No new files. Both changes are enhancements to existing Spec-004 files within the established `backend/app/` layout.

## Complexity Tracking

> No Constitution Check violations. No complexity justifications needed.

## Phase 0: Research (completed)

See [research.md](./research.md) for gap analysis and decisions:

| ID | Topic | Decision |
|----|-------|----------|
| R1 | Tool response format | Structured JSON with `status`, `message`, `data` fields |
| R2 | User ID injection | Keep current approach (parameter in instructions + tool validation) |
| R3 | Tool invocation logging | Centralized in AgentService via Python `logging` module |
| R4 | System prompt | Enhanced with 8 behavioral rules for edge case handling |
| R5 | Input validation | Title max 200 chars, description max 2000 chars |
| R6 | Error format | Standardized `{"status": "error", "message": "..."}` |

## Phase 1: Design (completed)

### Data Model
See [data-model.md](./data-model.md):
- **Tool Invocation**: Logical entity (not persisted), returned in API response and logged
- **Agent Instruction Context**: Ephemeral per-request, reconstructed from JWT + DB
- No database schema changes required

### Tool Contracts
See [contracts/mcp-tools.md](./contracts/mcp-tools.md):
- 5 tool definitions with parameter schemas, validation rules, success/error response formats
- Agent system prompt contract with 8 behavioral rules
- Logging format contract with sanitization rules

### Quickstart
See [quickstart.md](./quickstart.md) for testing steps.

## Implementation Phases (for /sp.tasks)

### Phase 1: MCP Tool Enhancement (todo_mcp.py)

**Goal**: Refactor all 5 tools to return structured JSON responses with enhanced validation.

1. **T001**: Create JSON response helper functions (`success_response`, `error_response`) at the top of `todo_mcp.py`
2. **T002**: Refactor `add_task` — add title length validation (1-200 chars), description length validation (0-2000 chars), return structured JSON
3. **T003**: Refactor `list_tasks` — return structured JSON with tasks array and count
4. **T004**: Refactor `update_task` — add field length validation, return structured JSON
5. **T005**: Refactor `complete_task` — return structured JSON with completion status
6. **T006**: Refactor `delete_task` — return structured JSON with deleted task info

### Phase 2: Agent System Prompt Enhancement (agent_service.py)

**Goal**: Replace the basic system prompt with the enhanced version from the contracts.

7. **T007**: Replace the existing agent instructions string with the comprehensive system prompt (8 behavioral rules, tool descriptions, response format guidelines)

### Phase 3: Tool Invocation Logging (agent_service.py)

**Goal**: Add centralized logging for all tool invocations.

8. **T008**: Add `import logging` and create logger at module level
9. **T009**: After extracting tool_calls from agent result, log each one with `[TOOL_CALL]` format (tool_name, sanitized input, output_status, timestamp)

### Phase 4: Verification & Edge Cases

**Goal**: Verify all edge cases from the spec are handled correctly.

10. **T010**: Verify ambiguous message handling ("hello" → no tools, "delete it" → clarification)
11. **T011**: Verify task-not-found produces friendly error (not system crash)
12. **T012**: Verify user isolation (user A cannot see user B's tasks)
13. **T013**: Verify tool_calls array is populated in ChatResponse for all tool-invoking messages

## Agent Coordination

| Phase | Agent | Responsibility |
|-------|-------|---------------|
| 1 | Backend Agent (fastapi-backend-specialist) | MCP tool refactoring with JSON responses and validation |
| 2-3 | Backend Agent (fastapi-backend-specialist) | System prompt enhancement and logging |
| 4 | Manual verification | Edge case testing via chat UI |

**Execution order**: Sequential (1 → 2 → 3 → 4).
Phase 1 (tool responses) should complete before Phase 2 (system prompt) since the prompt references the structured response format.

## Risks

1. **Agent behavior unpredictability**: Enhanced system prompt may not achieve 90% intent recognition on first try. Mitigation: Iterative prompt refinement based on test results.
2. **Structured JSON breaking agent parsing**: If the agent tries to display raw JSON to users instead of interpreting it. Mitigation: System prompt explicitly instructs agent to use natural language, never show JSON.
3. **Logging performance**: Centralized logging adds minimal overhead per request. Mitigation: Use `logging.info()` (async-compatible), no DB writes for logs.
