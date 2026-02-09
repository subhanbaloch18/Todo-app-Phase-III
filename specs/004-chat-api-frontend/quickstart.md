# Quickstart: Chat API & Frontend Integration Layer

**Feature**: 004-chat-api-frontend
**Date**: 2026-02-09

## Prerequisites

- Python 3.10+ installed
- Node.js 18+ installed
- Neon PostgreSQL database provisioned (from Phase-2)
- Backend running with existing User/Task tables
- Frontend running with Better Auth configured
- OpenAI API key with access to GPT models

## Backend Setup

### 1. Install new dependencies

```bash
cd backend/
pip install openai-agents mcp
```

Add to `requirements.txt`:
```
openai-agents
mcp
```

### 2. Set environment variables

Add to `backend/.env`:
```
OPENAI_API_KEY=sk-your-openai-api-key
```

### 3. Create database models

New files to create:
- `backend/app/models/conversation.py` — Conversation SQLModel
- `backend/app/models/message.py` — Message SQLModel

### 4. Create schemas

New file:
- `backend/app/schemas/chat.py` — ChatRequest, ChatResponse, ToolCall

### 5. Create chat service

New file:
- `backend/app/services/chat_service.py` — Conversation and message
  persistence logic

### 6. Create agent runner

New file:
- `backend/app/services/agent_service.py` — Agent configuration and
  execution via OpenAI Agents SDK

### 7. Create MCP server

New file:
- `backend/app/mcp/todo_mcp.py` — MCP tool definitions (add_task,
  list_tasks, update_task, complete_task, delete_task)

### 8. Create chat route

New file:
- `backend/app/routes/chat.py` — POST /api/{user_id}/chat,
  GET /api/{user_id}/conversations,
  GET /api/{user_id}/conversations/{conversation_id}/messages

### 9. Register route in main.py

```python
from .routes import chat
app.include_router(chat.router, prefix="")
```

## Frontend Setup

### 1. Install ChatKit

```bash
cd frontend/
npm install @openai/chatkit-react
```

### 2. Add ChatKit script

Add to `frontend/app/layout.tsx` `<head>`:
```html
<script src="https://cdn.platform.openai.com/deployments/chatkit/chatkit.js" async />
```

### 3. Create chat page

New file:
- `frontend/app/chat/page.tsx` — ChatKit integration with custom
  backend endpoint

## Verification Steps

1. Start backend: `cd backend && uvicorn app.main:app --reload`
2. Start frontend: `cd frontend && npm run dev`
3. Sign in via the existing auth flow
4. Navigate to `/chat`
5. Type "Add a task called test chat" and press Enter
6. Verify: AI responds with confirmation
7. Verify: Task appears in the tasks list
8. Verify: Conversation persists on page refresh

## Request/Response Example

**Request**:
```
POST /api/{user_id}/chat
Authorization: Bearer <jwt-token>
Content-Type: application/json

{
  "message": "Add a task called buy groceries"
}
```

**Response**:
```json
{
  "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
  "response": "I've added a new task 'buy groceries' to your list.",
  "tool_calls": [
    {
      "tool_name": "add_task",
      "input": {"title": "buy groceries", "description": ""},
      "output": "Task 'buy groceries' created successfully."
    }
  ]
}
```
