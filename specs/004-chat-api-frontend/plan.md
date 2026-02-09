# Implementation Plan: Chat API & Frontend Integration Layer

**Branch**: `004-chat-api-frontend` | **Date**: 2026-02-09 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/004-chat-api-frontend/spec.md`

## Summary

Build a secure, stateless Chat API endpoint (`POST /api/{user_id}/chat`)
that persists conversation history in Neon PostgreSQL, delegates natural
language messages to an OpenAI Agents SDK agent backed by MCP tools for
todo operations, and integrates with an OpenAI ChatKit frontend. The API
also exposes conversation listing and message retrieval endpoints.

## Technical Context

**Language/Version**: Python 3.10+ (backend), TypeScript (frontend)
**Primary Dependencies**: FastAPI, openai-agents, mcp, SQLModel (backend); @openai/chatkit-react (frontend)
**Storage**: Neon Serverless PostgreSQL via SQLModel ORM (asyncpg driver)
**Testing**: pytest (backend), manual verification (frontend)
**Target Platform**: Web application (Linux server backend, browser frontend)
**Project Type**: Web application (backend + frontend)
**Performance Goals**: 95% of chat requests complete within 10 seconds (SC-001)
**Constraints**: Stateless backend (no in-memory session data), max 4000 char messages
**Scale/Scope**: 10+ concurrent users, persistent conversations

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| # | Principle | Status | Evidence |
|---|-----------|--------|----------|
| 1 | Spec-driven development first | PASS | spec.md with 4 user stories, 15 FRs, 7 SCs created before plan |
| 2 | AI interaction via MCP architecture | PASS | Agent delegates to MCP tools; frontend talks only to Chat API |
| 3 | Security by design | PASS | JWT on all endpoints, user_id match verification, ownership checks |
| 4 | No manual coding | PASS | All implementation via spec-driven workflow and specialized agents |
| 5 | Clear separation of concerns | PASS | 4 layers: ChatKit (frontend), FastAPI (backend), Agents SDK+MCP (agent), Neon+SQLModel (DB) |
| 6 | Stateless backend | PASS | All context reconstructed from DB per request; no in-memory state |
| 7 | RESTful API conventions | PASS | POST for chat, GET for listing; proper status codes (400/401/403/404/503) |
| 8 | Agentic Dev Stack workflow | PASS | constitution → spec → plan (this) → tasks → implement |

**Gate result**: ALL PASS — proceed to implementation planning.

## Project Structure

### Documentation (this feature)

```text
specs/004-chat-api-frontend/
├── plan.md                    # This file
├── research.md                # Phase 0: technology research
├── data-model.md              # Phase 1: entity definitions
├── quickstart.md              # Phase 1: setup guide
├── contracts/
│   └── chat-api.yaml          # Phase 1: OpenAPI contract
├── checklists/
│   └── requirements.md        # Spec quality checklist
└── tasks.md                   # Phase 2: (created by /sp.tasks)
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── main.py                # Register chat router (modify)
│   ├── config.py              # Add OPENAI_API_KEY setting (modify)
│   ├── database.py            # Existing (no change)
│   ├── models/
│   │   ├── __init__.py        # Export new models (modify)
│   │   ├── user.py            # Add conversations relationship (modify)
│   │   ├── task.py            # Existing (no change)
│   │   ├── conversation.py    # NEW: Conversation SQLModel
│   │   └── message.py         # NEW: Message SQLModel
│   ├── schemas/
│   │   ├── chat.py            # NEW: ChatRequest, ChatResponse, ToolCall
│   │   └── conversation.py    # NEW: ConversationSummary, MessageRead
│   ├── services/
│   │   ├── task_service.py    # Existing (no change)
│   │   ├── chat_service.py    # NEW: conversation/message CRUD
│   │   └── agent_service.py   # NEW: Agent runner + MCP integration
│   ├── mcp/
│   │   └── todo_mcp.py        # NEW: MCP tool definitions
│   ├── routes/
│   │   ├── auth.py            # Existing (no change)
│   │   ├── tasks.py           # Existing (no change)
│   │   └── chat.py            # NEW: chat and conversation endpoints
│   └── middleware/
│       └── auth.py            # Existing (no change)
├── requirements.txt           # Add openai-agents, mcp (modify)
└── .env                       # Add OPENAI_API_KEY (modify)

frontend/
├── app/
│   ├── layout.tsx             # Add ChatKit script tag (modify)
│   └── chat/
│       └── page.tsx           # NEW: ChatKit integration page
├── lib/
│   └── chat-api.ts            # NEW: Chat API client functions
└── package.json               # Add @openai/chatkit-react (modify)
```

**Structure Decision**: Web application structure (Option 2) — extends
the existing `backend/` + `frontend/` layout established in Phase-2.
New files are added within existing directory conventions. The `mcp/`
subdirectory is new under `backend/app/` for MCP tool definitions.

## Complexity Tracking

> No Constitution Check violations. No complexity justifications needed.

## Phase 0: Research (completed)

See [research.md](./research.md) for all decisions:

| ID | Topic | Decision |
|----|-------|----------|
| R1 | Agent SDK | `openai-agents` with manual history via `to_input_list()` |
| R2 | MCP Server | Official `mcp` package, stdio transport, `@mcp.tool()` |
| R3 | User context | Inject `user_id` from JWT into agent instructions |
| R4 | Frontend | `@openai/chatkit-react` with custom backend config |
| R5 | History rebuild | Query all messages by conversation_id per request |
| R6 | DB models | Conversation + Message with UUID PKs, FK to users |

## Phase 1: Design (completed)

### Data Model
See [data-model.md](./data-model.md):
- **Conversation**: id, user_id, created_at, updated_at
- **Message**: id, conversation_id, user_id, role, content, created_at
- Indexes on user_id, conversation_id, created_at

### API Contracts
See [contracts/chat-api.yaml](./contracts/chat-api.yaml):
- `POST /api/{user_id}/chat` — send message, get AI response
- `GET /api/{user_id}/conversations` — list user's conversations
- `GET /api/{user_id}/conversations/{conversation_id}/messages` — get history

### Quickstart
See [quickstart.md](./quickstart.md) for setup steps.

## Implementation Phases (for /sp.tasks)

### Phase 1: Database Layer
1. Create Conversation model (backend/app/models/conversation.py)
2. Create Message model (backend/app/models/message.py)
3. Update User model with conversations relationship
4. Update models __init__.py to export new models
5. Add new dependencies to requirements.txt

### Phase 2: Schemas & Services
1. Create ChatRequest, ChatResponse, ToolCall schemas
2. Create ConversationSummary, MessageRead schemas
3. Create ChatService (conversation/message CRUD)

### Phase 3: MCP Tools
1. Create MCP server with todo tool definitions
2. Tools: add_task, list_tasks, update_task, complete_task, delete_task
3. Each tool receives user_id and operates on that user's data

### Phase 4: Agent Service
1. Create AgentService wrapping OpenAI Agents SDK
2. Configure agent with MCP server
3. Implement stateless run: accept messages list, return response + tool_calls

### Phase 5: Chat API Route
1. Create POST /api/{user_id}/chat endpoint
2. Create GET /api/{user_id}/conversations endpoint
3. Create GET /api/{user_id}/conversations/{conversation_id}/messages endpoint
4. Implement JWT validation and user_id matching
5. Implement conversation ownership checks
6. Wire up ChatService and AgentService

### Phase 6: Frontend Integration
1. Install @openai/chatkit-react
2. Add ChatKit script to layout
3. Create /chat page with ChatKit component
4. Configure custom API endpoint with JWT headers
5. Handle error display and loading states

### Phase 7: Configuration & Wiring
1. Add OPENAI_API_KEY to config.py and .env
2. Register chat router in main.py
3. Verify table creation on startup

## Agent Coordination

| Phase | Agent | Responsibility |
|-------|-------|---------------|
| 1 | DB Agent (neon-db-manager) | Conversation + Message models, indexes |
| 2 | Backend Agent (fastapi-backend-specialist) | Pydantic schemas, ChatService |
| 3-4 | Backend Agent (fastapi-backend-specialist) | MCP tools, AgentService |
| 5 | Backend Agent (fastapi-backend-specialist) | Chat route endpoints |
| 6 | Frontend Agent (nextjs-ui-builder) | ChatKit integration |
| 7 | Backend Agent (fastapi-backend-specialist) | Configuration wiring |

**Execution order**: Sequential (1 → 2 → 3 → 4 → 5 → 6 → 7).
Phases 1-2 are prerequisites for all subsequent phases.
Phase 6 (frontend) can begin after Phase 5 (API route) is complete.

## Risks

1. **OpenAI Agents SDK API changes**: The SDK is relatively new.
   Mitigation: Pin version in requirements.txt.
2. **ChatKit custom backend compatibility**: The ChatKit custom
   backend API format may differ from our response format.
   Mitigation: Research confirmed CustomApiConfig approach; may need
   adapter layer.
3. **Agent response latency**: AI responses may exceed 10-second
   target for complex multi-tool operations.
   Mitigation: Set agent timeout; return partial results on timeout.
