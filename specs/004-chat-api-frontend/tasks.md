# Tasks: Chat API & Frontend Integration Layer

**Input**: Design documents from `/specs/004-chat-api-frontend/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/chat-api.yaml, quickstart.md

**Tests**: Not explicitly requested in spec. Tests omitted.

**Organization**: Tasks grouped by user story to enable independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/app/`, `frontend/app/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Install dependencies and configure environment

- [x] T001 [P] Add `openai-agents` and `mcp` to backend/requirements.txt
- [x] T002 [P] Add `OPENAI_API_KEY` setting to backend/app/config.py with `os.getenv("OPENAI_API_KEY")` and update backend/.env with placeholder
- [x] T003 [P] Install `@openai/chatkit-react` by updating frontend/package.json dependencies
- [x] T004 Create backend/app/mcp/ directory with backend/app/mcp/__init__.py

**Checkpoint**: Dependencies installed, environment configured

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Database models and schemas that ALL user stories depend on

**CRITICAL**: No user story work can begin until this phase is complete

- [x] T005 [P] Create Conversation SQLModel in backend/app/models/conversation.py with fields: id (UUID PK), user_id (UUID FK to users.id CASCADE), created_at (datetime), updated_at (datetime); indexes on user_id and updated_at; relationship to User and Messages per data-model.md
- [x] T006 [P] Create Message SQLModel in backend/app/models/message.py with fields: id (UUID PK), conversation_id (UUID FK to conversations.id CASCADE), user_id (UUID FK to users.id CASCADE), role (str max 20, "user" or "assistant"), content (text NOT NULL), created_at (datetime); indexes on conversation_id, user_id, created_at; relationships to Conversation and User per data-model.md
- [x] T007 Add conversations relationship (`List["Conversation"]`) to User model in backend/app/models/user.py with `Relationship(back_populates="user")`
- [x] T008 Update backend/app/models/__init__.py to import and export Conversation and Message models so SQLModel.metadata.create_all picks them up
- [x] T009 [P] Create ChatRequest and ChatResponse Pydantic schemas in backend/app/schemas/chat.py: ChatRequest(message: str min 1 max 4000, conversation_id: Optional[UUID]); ChatResponse(conversation_id: UUID, response: str, tool_calls: List[ToolCall]); ToolCall(tool_name: str, input: dict, output: str) per contracts/chat-api.yaml
- [x] T010 [P] Create ConversationSummary and MessageRead Pydantic schemas in backend/app/schemas/conversation.py: ConversationSummary(id: UUID, created_at: datetime, updated_at: datetime); MessageRead(id: UUID, role: str, content: str, created_at: datetime) per contracts/chat-api.yaml
- [x] T011 Create ChatService class in backend/app/services/chat_service.py with methods: create_conversation(user_id) -> Conversation, get_conversation(conversation_id, user_id) -> Optional[Conversation], list_conversations(user_id) -> List[Conversation] ordered by updated_at desc, add_message(conversation_id, user_id, role, content) -> Message, get_messages(conversation_id, user_id) -> List[Message] ordered by created_at asc, update_conversation_timestamp(conversation_id); all queries filtered by user_id for isolation
- [x] T012 Create MCP tool definitions in backend/app/mcp/todo_mcp.py using FastMCP: define 5 tools — add_task(title, description) -> str, list_tasks() -> str, update_task(task_id, title, description) -> str, complete_task(task_id) -> str, delete_task(task_id) -> str; each tool receives user_id via context and delegates to TaskService for DB operations; include docstrings for LLM schema generation
- [x] T013 Create AgentService class in backend/app/services/agent_service.py: configure Agent with name="TodoAssistant", instructions template that includes user_id and system prompt for task management, mcp_servers=[todo_mcp_server]; implement run_agent(messages: List[dict], user_id: UUID) -> dict with keys "response" (str) and "tool_calls" (List[dict]); use Runner.run() with manual history; extract tool_calls from result.new_items (ToolCallItem, ToolCallOutputItem); handle agent timeout with 503 error

**Checkpoint**: Foundation ready — models created, schemas defined, services implemented, MCP tools defined, agent configured. User story implementation can begin.

---

## Phase 3: User Story 1 — Send Chat Message and Receive AI Response (Priority: P1)

**Goal**: Authenticated user sends a message, gets AI response with tool calls, conversation persisted

**Independent Test**: Send a single message as authenticated user → verify AI responds, message stored, conversation_id returned

### Implementation for User Story 1

- [x] T014 [US1] Create chat route file backend/app/routes/chat.py with POST /api/{user_id}/chat endpoint: accept ChatRequest body, depend on get_current_user for JWT validation, verify user_id path param matches current_user.id (403 if mismatch), if conversation_id provided then verify ownership via ChatService (404 if not found, 403 if wrong user), if no conversation_id then create new conversation, store user message via ChatService, fetch conversation history from DB, call AgentService.run_agent with history and user_id, store assistant response message via ChatService, return ChatResponse with conversation_id, response text, and tool_calls array
- [x] T015 [US1] Add request validation to POST /api/{user_id}/chat in backend/app/routes/chat.py: validate message not empty (400), validate message length <= 4000 chars (400), validate conversation_id format if provided (400)
- [x] T016 [US1] Add error handling to POST /api/{user_id}/chat in backend/app/routes/chat.py: catch agent timeout/unavailability and return 503 with detail "AI service temporarily unavailable"; store user message before calling agent so it is not lost on failure; catch generic exceptions and return 500
- [x] T017 [US1] Register chat router in backend/app/main.py: import chat route module, add `app.include_router(chat.router, prefix="")` alongside existing auth and tasks routers

**Checkpoint**: User Story 1 functional — can send message via API, get AI response, conversation persists

---

## Phase 4: User Story 2 — Resume a Previous Conversation (Priority: P2)

**Goal**: User can list conversations and continue chatting in existing ones with full context

**Independent Test**: Create conversation with multiple messages, verify GET returns history, verify next message has context awareness

### Implementation for User Story 2

- [x] T018 [US2] Add GET /api/{user_id}/conversations endpoint to backend/app/routes/chat.py: depend on get_current_user for JWT, verify user_id matches (403), call ChatService.list_conversations(user_id), return List[ConversationSummary] ordered by updated_at desc; return empty list if no conversations
- [x] T019 [US2] Add GET /api/{user_id}/conversations/{conversation_id}/messages endpoint to backend/app/routes/chat.py: depend on get_current_user for JWT, verify user_id matches (403), verify conversation exists and belongs to user (404/403), call ChatService.get_messages(conversation_id, user_id), return List[MessageRead] ordered chronologically
- [x] T020 [US2] Verify context reconstruction in POST /api/{user_id}/chat: when conversation_id is provided, confirm ChatService.get_messages loads all prior messages, confirm they are formatted as agent input list (role + content dicts), confirm AgentService receives full history so AI response reflects awareness of prior context

**Checkpoint**: User Story 2 functional — conversations listed, history retrievable, context-aware responses for resumed conversations

---

## Phase 5: User Story 3 — Frontend Renders Chat in Real Time (Priority: P3)

**Goal**: ChatKit frontend sends messages, renders responses and tool calls, handles errors

**Independent Test**: Open /chat page, type message, verify loading state shown, verify response and tool calls rendered

### Implementation for User Story 3

- [x] T021 [US3] Create chat API client in frontend/lib/chat-api.ts: export sendMessage(userId, message, conversationId?, jwt) -> ChatResponse calling POST /api/{userId}/chat with Authorization Bearer header; export listConversations(userId, jwt) -> ConversationSummary[] calling GET /api/{userId}/conversations; export getMessages(userId, conversationId, jwt) -> MessageRead[] calling GET endpoint; define TypeScript interfaces ChatResponse, ToolCall, ConversationSummary, MessageRead matching contracts/chat-api.yaml schemas
- [x] T022 [US3] Skipped — ChatKit CDN script not needed; built custom chat UI instead of using ChatKit web component (ChatKit requires its own backend protocol incompatible with our FastAPI endpoint format)
- [x] T023 [US3] Create chat page at frontend/app/chat/page.tsx: custom chat UI with conversation sidebar, message bubbles, tool call rendering, optimistic updates, responsive design matching dashboard style
- [x] T024 [US3] Add error handling to frontend/app/chat/page.tsx: handle 401 errors with "Session expired, please sign in again" message and redirect to auth, handle 403 errors with "Access denied" message, handle 503 errors with "AI service temporarily unavailable, please try again" message, handle generic errors with fallback message

**Checkpoint**: User Story 3 functional — full end-to-end chat experience in browser with ChatKit

---

## Phase 6: User Story 4 — Stateless Server Behavior (Priority: P4)

**Goal**: Server retains zero in-memory state; survives restarts; concurrent users isolated

**Independent Test**: Send messages, restart server, verify next message in same conversation works with full context; verify two concurrent users have isolated conversations

### Implementation for User Story 4

- [x] T025 [US4] Audit backend/app/services/agent_service.py: PASS — AgentService uses @staticmethod, creates fresh MCPServerStdio+Agent per call, Runner.run() receives messages from DB, no module/class-level state
- [x] T026 [US4] Audit backend/app/services/chat_service.py: PASS — ChatService takes request-scoped session, all methods query/commit DB, no in-memory cache, get_messages always runs SELECT
- [x] T027 [US4] Audit backend/app/routes/chat.py: PASS — no module-level mutable state, no global dicts/caches, each handler creates ChatService(session) from DI, fully independent requests

**Checkpoint**: User Story 4 verified — stateless architecture confirmed, concurrent user isolation guaranteed by user_id filtering

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Edge case hardening and final integration verification

- [x] T028 [P] Edge cases already handled: conversation_id not found returns 404 (chat.py:61-64), long conversations pass all messages to agent per R5 design decision
- [x] T029 [P] CORS verified: app-level CORSMiddleware with allow_methods=["*"], allow_headers=["*"] covers all routes including new chat endpoints; localhost:3000 included
- [x] T030 End-to-end flow ready for manual verification: backend routes registered, frontend chat page built, API client configured — test by starting both servers, signing in, navigating to /chat

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Depends on Setup — BLOCKS all user stories
- **US1 (Phase 3)**: Depends on Foundational (Phase 2) — core chat endpoint
- **US2 (Phase 4)**: Depends on US1 (Phase 3) — adds listing/history on top of chat
- **US3 (Phase 5)**: Depends on US1 (Phase 3) — frontend needs working API
- **US4 (Phase 6)**: Depends on US1+US2 (Phase 3+4) — audit after implementation
- **Polish (Phase 7)**: Depends on all user stories

### User Story Dependencies

- **US1 (P1)**: Can start after Foundational — no story dependencies
- **US2 (P2)**: Depends on US1 being complete (extends chat route with GET endpoints)
- **US3 (P3)**: Depends on US1 being complete (frontend calls the POST endpoint). Can run in parallel with US2.
- **US4 (P4)**: Depends on US1+US2 (audits the implemented code)

### Within Each User Story

- Models before services (Phase 2)
- Services before routes (Phase 2 → Phase 3)
- Routes before frontend (Phase 3 → Phase 5)
- Core implementation before error handling
- Story complete before moving to next priority

### Parallel Opportunities

- **Phase 1**: T001, T002, T003 can all run in parallel (different files)
- **Phase 2**: T005+T006 (models), T009+T010 (schemas) can run in parallel within their groups
- **Phase 3-4**: US3 (frontend) can start in parallel with US2 (listing endpoints) after US1 is done
- **Phase 7**: T028, T029 can run in parallel (different concerns)

---

## Parallel Example: Phase 2 Foundation

```bash
# Launch model creation in parallel:
Task: "Create Conversation model in backend/app/models/conversation.py"
Task: "Create Message model in backend/app/models/message.py"

# Launch schema creation in parallel:
Task: "Create chat schemas in backend/app/schemas/chat.py"
Task: "Create conversation schemas in backend/app/schemas/conversation.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T004)
2. Complete Phase 2: Foundational (T005-T013)
3. Complete Phase 3: User Story 1 (T014-T017)
4. **STOP and VALIDATE**: Test POST /api/{user_id}/chat independently
5. Deploy/demo if ready — core chat loop works

### Incremental Delivery

1. Setup + Foundational → Foundation ready
2. Add US1 → Test chat endpoint → Demo (MVP!)
3. Add US2 → Test conversation listing/resume → Demo
4. Add US3 → Test ChatKit frontend → Demo (full UI!)
5. Add US4 → Audit statelessness → Final validation
6. Polish → Edge cases + end-to-end verification

### Agent Coordination

| Phase | Agent | Tasks |
|-------|-------|-------|
| 1-2 | DB Agent (neon-db-manager) | T005-T008 (models) |
| 2 | Backend Agent (fastapi-backend-specialist) | T009-T013 (schemas, services, MCP, agent) |
| 3-4 | Backend Agent (fastapi-backend-specialist) | T014-T020 (routes, validation, error handling) |
| 5 | Frontend Agent (nextjs-ui-builder) | T021-T024 (ChatKit integration) |
| 6-7 | Backend Agent (fastapi-backend-specialist) | T025-T030 (audit, polish, verification) |

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story is independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- MCP tools (T012) and Agent service (T013) are foundational because US1 depends on them
