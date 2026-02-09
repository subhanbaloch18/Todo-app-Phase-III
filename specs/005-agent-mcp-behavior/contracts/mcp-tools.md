# MCP Tool Contracts: Agent + MCP Behavior Layer

**Feature**: 005-agent-mcp-behavior | **Date**: 2026-02-09

## Overview

All 5 MCP tools are registered on a `FastMCP("TodoMCP")` server running as a stdio subprocess. Each tool receives `user_id` as a required parameter and returns a JSON string with `status` and `message` fields.

---

## Tool 1: add_task

**Purpose**: Create a new task for the authenticated user.

### Parameters
| Name | Type | Required | Validation | Description |
|------|------|----------|------------|-------------|
| title | string | Yes | 1-200 chars, non-whitespace | Task title |
| description | string | No | 0-2000 chars | Task description |
| user_id | string | Yes | Valid UUID format | Authenticated user's ID |

### Success Response
```json
{
  "status": "success",
  "message": "Task created successfully: 'Buy groceries'",
  "data": {
    "task_id": "a1b2c3d4-...",
    "title": "Buy groceries",
    "description": ""
  }
}
```

### Error Responses
| Condition | Response |
|-----------|----------|
| Missing user_id | `{"status": "error", "message": "user_id is required"}` |
| Empty title | `{"status": "error", "message": "Task title cannot be empty"}` |
| Title too long | `{"status": "error", "message": "Task title must be 200 characters or less"}` |
| Invalid UUID | `{"status": "error", "message": "Invalid user_id format"}` |
| DB error | `{"status": "error", "message": "Failed to create task: <detail>"}` |

---

## Tool 2: list_tasks

**Purpose**: Retrieve all tasks belonging to the authenticated user.

### Parameters
| Name | Type | Required | Validation | Description |
|------|------|----------|------------|-------------|
| user_id | string | Yes | Valid UUID format | Authenticated user's ID |

### Success Response (with tasks)
```json
{
  "status": "success",
  "message": "Found 3 task(s)",
  "data": {
    "tasks": [
      {"task_id": "...", "title": "Buy groceries", "description": "", "completed": false},
      {"task_id": "...", "title": "Finish report", "description": "Q4 numbers", "completed": false},
      {"task_id": "...", "title": "Call dentist", "description": "", "completed": true}
    ],
    "count": 3
  }
}
```

### Success Response (no tasks)
```json
{
  "status": "success",
  "message": "You have no tasks yet. Try adding one!",
  "data": {"tasks": [], "count": 0}
}
```

### Error Responses
| Condition | Response |
|-----------|----------|
| Missing user_id | `{"status": "error", "message": "user_id is required"}` |
| Invalid UUID | `{"status": "error", "message": "Invalid user_id format"}` |

---

## Tool 3: update_task

**Purpose**: Update the title and/or description of an existing task.

### Parameters
| Name | Type | Required | Validation | Description |
|------|------|----------|------------|-------------|
| task_id | string | Yes | Valid UUID format | Task to update |
| title | string | No | 1-200 chars if provided | New title |
| description | string | No | 0-2000 chars if provided | New description |
| user_id | string | Yes | Valid UUID format | Authenticated user's ID |

### Success Response
```json
{
  "status": "success",
  "message": "Task updated successfully: 'Buy organic groceries'",
  "data": {
    "task_id": "...",
    "title": "Buy organic groceries",
    "description": ""
  }
}
```

### Error Responses
| Condition | Response |
|-----------|----------|
| Missing user_id | `{"status": "error", "message": "user_id is required"}` |
| Missing task_id | `{"status": "error", "message": "task_id is required"}` |
| No fields provided | `{"status": "error", "message": "At least one field (title or description) must be provided"}` |
| Task not found | `{"status": "error", "message": "Task not found or you don't have permission to update it"}` |
| Invalid UUID | `{"status": "error", "message": "Invalid UUID format"}` |

---

## Tool 4: complete_task

**Purpose**: Toggle the completion status of a task.

### Parameters
| Name | Type | Required | Validation | Description |
|------|------|----------|------------|-------------|
| task_id | string | Yes | Valid UUID format | Task to complete/uncomplete |
| user_id | string | Yes | Valid UUID format | Authenticated user's ID |

### Success Response
```json
{
  "status": "success",
  "message": "Task 'Buy groceries' marked as completed",
  "data": {
    "task_id": "...",
    "title": "Buy groceries",
    "completed": true
  }
}
```

### Error Responses
| Condition | Response |
|-----------|----------|
| Missing user_id | `{"status": "error", "message": "user_id is required"}` |
| Missing task_id | `{"status": "error", "message": "task_id is required"}` |
| Task not found | `{"status": "error", "message": "Task not found or you don't have permission to modify it"}` |
| Invalid UUID | `{"status": "error", "message": "Invalid UUID format"}` |

---

## Tool 5: delete_task

**Purpose**: Permanently delete a task.

### Parameters
| Name | Type | Required | Validation | Description |
|------|------|----------|------------|-------------|
| task_id | string | Yes | Valid UUID format | Task to delete |
| user_id | string | Yes | Valid UUID format | Authenticated user's ID |

### Success Response
```json
{
  "status": "success",
  "message": "Task 'Buy groceries' deleted successfully",
  "data": {
    "task_id": "...",
    "title": "Buy groceries"
  }
}
```

### Error Responses
| Condition | Response |
|-----------|----------|
| Missing user_id | `{"status": "error", "message": "user_id is required"}` |
| Missing task_id | `{"status": "error", "message": "task_id is required"}` |
| Task not found | `{"status": "error", "message": "Task not found or you don't have permission to delete it"}` |
| Invalid UUID | `{"status": "error", "message": "Invalid UUID format"}` |

---

## Agent System Prompt Contract

The agent system prompt MUST include:

```
You are a helpful task management assistant. You help users manage their todo tasks through natural language conversation.

The current user's ID is {user_id}. You MUST pass user_id='{user_id}' to every tool call.

## Available Tools
- add_task: Create a new task (requires title, optional description)
- list_tasks: Show all tasks for the user
- update_task: Change a task's title or description (requires task_id)
- complete_task: Mark a task as done or undone (requires task_id)
- delete_task: Remove a task permanently (requires task_id)

## Behavior Rules
1. For task operations, always use the appropriate tool. Never simulate or fabricate task data.
2. When the user references a task by name (not ID), first call list_tasks to find the matching task_id, then perform the requested operation.
3. If the user's intent is ambiguous (e.g., "delete it" without specifying which task), ask for clarification and suggest listing their tasks.
4. For non-task messages (greetings, general questions), respond conversationally without calling any tools.
5. After every successful tool operation, confirm what was done in a friendly, concise message.
6. If a tool returns an error status, explain the issue helpfully and suggest next steps.
7. Never expose internal IDs (user_id, task UUIDs) to the user unless they specifically ask.
8. If multiple operations are requested in one message, execute them one at a time in order.

## Response Format
- Be concise and friendly
- Use natural language, not JSON or code blocks
- Confirm successful operations with the task title
- On errors, explain what went wrong and how to fix it
```

## Logging Contract

Every tool invocation MUST be logged with:

```
[TOOL_CALL] {timestamp} | tool={tool_name} | input={sanitized_input} | output_status={success|error} | duration={ms}
```

- `sanitized_input`: Input dict with `user_id` field removed (privacy)
- `output_status`: Extracted from the JSON `status` field
- `duration`: Time from tool call start to result received
