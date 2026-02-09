# Research: Agent + MCP Behavior Layer

**Feature**: 005-agent-mcp-behavior | **Date**: 2026-02-09

## Existing Implementation Analysis

The Spec-004 implementation already provides a working agent + MCP stack. This research identifies gaps between the current implementation and Spec-5 requirements.

### Current State (from Spec-004)

| Component | File | Status |
|-----------|------|--------|
| MCP Server | `backend/app/mcp/todo_mcp.py` | 5 tools implemented |
| Agent Service | `backend/app/services/agent_service.py` | Runs agent with MCP tools |
| Chat Route | `backend/app/routes/chat.py` | Endpoint with JWT + user isolation |
| Chat Service | `backend/app/services/chat_service.py` | Conversation/message CRUD |
| Schemas | `backend/app/schemas/chat.py` | ChatRequest/Response/ToolCall |

### Gap Analysis

| Requirement | Current State | Gap | Priority |
|-------------|---------------|-----|----------|
| FR-001: NL intent recognition | Agent instructions basic | Need refined system prompt for edge cases | P1 |
| FR-002: 5 distinct tools | All 5 exist | No gap | - |
| FR-003: User isolation via JWT | user_id from JWT, passed in instructions | Tool receives user_id as parameter; agent could omit it | P2 |
| FR-004: Structured result (status + message) | Tools return plain strings | Need structured JSON with `status` field | P1 |
| FR-005: Input validation | Basic checks (empty user_id, empty title) | Missing: title length limits, description length limits | P2 |
| FR-006: Task-not-found handling | Returns error string | Works but not standardized format | P3 |
| FR-007: Stateless execution | Stateless ✓ | No gap | - |
| FR-008: Message persistence | Both user and assistant persisted | No gap | - |
| FR-009: tool_calls in response | Extracted from agent result | No gap | - |
| FR-010: Tool invocation logging | Not implemented | Need logging with timestamp, name, input, output | P1 |
| FR-011: AI service unavailable handling | Returns 503 | User message persisted before agent call ✓ | - |
| FR-012: Resume across restarts | Full history from DB | No gap | - |

## Research Decisions

### R1: Structured Tool Responses

**Options**:
1. Return JSON strings from tools → agent parses and relays
2. Return formatted text strings → human-readable as-is
3. Return JSON with `status` field → agent formats for user

**Decision**: Option 3 — Return JSON strings with `{"status": "success|error", "message": "...", "data": {...}}` format. This satisfies FR-004 while giving the agent structured data to compose its response.

**Rationale**: The agent can interpret the status field to adjust its tone (success → cheerful confirmation, error → helpful guidance). Structured format also simplifies logging (FR-010).

### R2: User ID Injection Strategy

**Options**:
1. Pass user_id as tool parameter (current approach) — relies on agent always including it
2. Inject user_id into MCP server environment — server reads from env on each call
3. Hybrid: pass in instructions AND validate server-side

**Decision**: Option 1 (current) with enhanced agent instructions. The MCP server already validates user_id is present and rejects calls without it. The agent instructions explicitly mandate passing user_id on every call.

**Rationale**: MCP stdio transport creates a fresh subprocess per agent run. Environment injection would work but adds complexity. The current approach is safe because: (a) user_id is injected into instructions from the verified JWT, (b) every tool validates user_id is non-empty, (c) tools query by user_id ensuring isolation even if a wrong ID were somehow passed.

### R3: Tool Invocation Logging

**Options**:
1. Python `logging` module in each tool function
2. Centralized logging in AgentService after extracting tool_calls
3. Database logging (new ToolInvocation table)

**Decision**: Option 2 — Centralized logging in AgentService. Log each tool call with `logging.info()` containing tool_name, sanitized input (remove user_id for log safety), output, and timestamp.

**Rationale**: Centralized logging avoids duplicating logging code across 5 tools. Using Python's logging module (not DB) keeps it simple and avoids additional DB writes per tool call. Logs can be searched/filtered with standard tools.

### R4: Agent System Prompt Enhancement

**Decision**: Enhance the agent system prompt to handle edge cases:
- Ambiguous commands ("delete it") → ask for clarification
- Non-task messages ("hello") → respond conversationally without tools
- Multiple operations in one message → execute sequentially
- Task identification by title (not just ID) → use list_tasks first, then operate by ID

**Rationale**: The current prompt is minimal. FR-001 requires 90% intent recognition accuracy for clear instructions. A more detailed system prompt improves accuracy without code changes.

### R5: Input Validation Enhancement

**Decision**: Add validation for:
- Task title: max 200 characters, must contain at least one non-whitespace character
- Task description: max 2000 characters
- user_id: UUID format validation (already exists)
- task_id: UUID format validation (already exists)

**Rationale**: FR-005 requires all tool inputs to be validated. Current validation catches empty values but not length limits.

### R6: Standardized Error Format

**Decision**: All tool error responses will follow the format:
```json
{"status": "error", "message": "Human-readable error description"}
```
All success responses will follow:
```json
{"status": "success", "message": "Human-readable confirmation", "data": {...}}
```

**Rationale**: Consistent format simplifies agent interpretation and enables frontend rendering differentiation between success/error states.
