# Data Model: Agent + MCP Behavior Layer

**Feature**: 005-agent-mcp-behavior | **Date**: 2026-02-09

## Key Entities

### Tool Invocation (Logical — Not Persisted)

A Tool Invocation represents a single tool call made by the AI agent during a response. It is extracted from the agent's execution result and returned in the API response for frontend display. It is logged via Python logging for debugging and traceability (FR-010).

| Field | Type | Description |
|-------|------|-------------|
| tool_name | string | Name of the MCP tool invoked (e.g., `add_task`, `list_tasks`) |
| input | dict | Parameters passed to the tool (sanitized — user_id excluded from logs) |
| output | string | The structured JSON result returned by the tool |
| timestamp | ISO 8601 | When the tool was invoked (captured during logging) |

**Note**: Tool Invocations are NOT stored in the database. They are:
1. Returned in the `tool_calls` array of `ChatResponse` (for frontend display)
2. Written to application logs via `logging.info()` (for debugging/traceability)

### Agent Instruction Context (Ephemeral — Per-Request)

The Agent Instruction Context is the set of behavioral rules provided to the AI agent on each request. It is reconstructed from scratch for every request — never persisted, never cached.

| Field | Type | Source |
|-------|------|--------|
| user_id | UUID | Extracted from verified JWT token |
| system_prompt | string | Static prompt template + injected user_id |
| available_tools | list | 5 MCP tools from todo_mcp.py |
| conversation_history | list[dict] | Reconstructed from DB messages |

## Existing Entities (No Schema Changes)

The following entities from prior specs are used but NOT modified:

- **Task** (Spec-003): `id`, `title`, `description`, `completed`, `user_id`, `created_at`, `updated_at`
- **Conversation** (Spec-004): `id`, `user_id`, `created_at`, `updated_at`
- **Message** (Spec-004): `id`, `conversation_id`, `user_id`, `role`, `content`, `created_at`
- **User** (Spec-001/002): `id`, `email`, `name`, `created_at`, `updated_at`

## Tool Response Schema (MCP Tool Output Format)

All 5 MCP tools will return JSON strings following this schema:

### Success Response
```json
{
  "status": "success",
  "message": "Human-readable confirmation text",
  "data": {
    // Tool-specific data (optional)
  }
}
```

### Error Response
```json
{
  "status": "error",
  "message": "Human-readable error description"
}
```

### Tool-Specific Data Payloads

**add_task** success data:
```json
{
  "task_id": "uuid",
  "title": "string",
  "description": "string"
}
```

**list_tasks** success data:
```json
{
  "tasks": [
    {
      "task_id": "uuid",
      "title": "string",
      "description": "string",
      "completed": true/false
    }
  ],
  "count": 3
}
```

**update_task** success data:
```json
{
  "task_id": "uuid",
  "title": "string",
  "description": "string"
}
```

**complete_task** success data:
```json
{
  "task_id": "uuid",
  "title": "string",
  "completed": true/false
}
```

**delete_task** success data:
```json
{
  "task_id": "uuid",
  "title": "string"
}
```

## Relationships

```
User (1) ──── (N) Task           [Spec-003]
User (1) ──── (N) Conversation   [Spec-004]
Conversation (1) ── (N) Message  [Spec-004]

Agent Instruction Context ──references──> User.id (from JWT)
Agent Instruction Context ──references──> Message[] (from DB)
Tool Invocation ──operates on──> Task (via TaskService)
Tool Invocation ──logged to──> Application Logs
Tool Invocation ──returned in──> ChatResponse.tool_calls
```
