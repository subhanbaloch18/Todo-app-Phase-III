<!--
Sync Impact Report:
- Version change: 1.0.0 → 2.0.0
- Modified principles:
  - "Spec-driven development first" → retained (unchanged)
  - "Security by design" → updated (added MCP tool isolation, conversation data)
  - "No manual coding (NON-NEGOTIABLE)" → retained (unchanged)
  - "Clear separation of concerns" → updated (added agent and MCP layers)
  - "RESTful API conventions" → retained (unchanged)
  - "Agentic Dev Stack workflow" → updated (new spec areas for Phase-3)
- Added principles:
  - "AI interaction via MCP architecture" (new)
  - "Stateless backend with persistent conversations" (new)
- Added sections: None (principles expanded within existing structure)
- Removed sections: None
- Templates requiring updates:
  - .specify/templates/plan-template.md: ⚠ pending (Constitution Check gates
    need updating when plan is generated; template itself is generic enough)
  - .specify/templates/spec-template.md: ✅ no update needed (generic template)
  - .specify/templates/tasks-template.md: ✅ no update needed (generic template)
- Follow-up TODOs:
  - RATIFICATION_DATE carried forward as TODO from v1.0.0
  - Separate specs required for: Chat API, Agent behavior, MCP tools,
    Conversation persistence (to be created via sp.specify)
-->

# Todo Full-Stack Web Application Constitution

## Core Principles

### Spec-driven development first
All behavior MUST be defined in specifications before implementation.
Every feature MUST be traceable to requirements in specs. Process quality
(specs, plans, prompts, iterations) is as important as final output.
The entire system MUST be reproducible from specs alone.

### AI interaction via MCP architecture
All task operations MUST be executed through MCP tools invoked by an
OpenAI Agents SDK agent. Users interact with the system exclusively
through natural language. The agent MUST interpret user intent, select
the correct MCP tool, and return confirmations or results. Direct CRUD
endpoints are NOT exposed to the frontend; the frontend communicates
only with the Chat API, which delegates to the agent layer.

### Security by design
Authentication and authorization MUST be enforced at every layer. All
API routes require a valid JWT. Users may only read, write, update, or
delete their own tasks and conversations. JWT signature MUST be verified
using a shared secret. MCP tools MUST enforce user-level data isolation
by receiving the authenticated user ID from the verified JWT context.
No secrets may be hardcoded in source code.

### No manual coding (NON-NEGOTIABLE)
No manual coding is allowed. All implementation MUST be generated from
specs and plans via the Agentic Dev Stack workflow (specify, plan, tasks,
implement). This constraint is absolute and applies to all layers.

### Clear separation of concerns
The system MUST maintain strict separation between four layers:
1. **Frontend** (OpenAI ChatKit) — UI and conversation rendering
2. **Backend** (FastAPI) — stateless Chat API, JWT verification, agent
   orchestration
3. **Agent + MCP** (OpenAI Agents SDK + MCP SDK) — AI reasoning and
   tool execution
4. **Database** (Neon PostgreSQL + SQLModel) — persistent storage for
   tasks, conversations, and messages

Each specialized agent handles its respective domain. No layer may
bypass another (e.g., frontend MUST NOT access the database directly).

### Stateless backend with persistent conversations
The FastAPI backend MUST remain stateless; no in-memory session data.
All conversation history and messages MUST be persisted in the database
so that users can resume conversations across sessions. The agent
reconstructs context from persisted messages on each request.

### RESTful API conventions
RESTful conventions MUST be followed for the Chat API and any supporting
endpoints. HTTP methods MUST be semantically correct. Proper status codes
MUST be returned (200, 201, 400, 401, 403, 404, 500). The backend MUST
validate all incoming data via Pydantic schemas.

### Agentic Dev Stack workflow
Follow the workflow: 1) sp.constitution, 2) sp.specify, 3) sp.plan,
4) sp.tasks, 5) sp.implement. Separate specs MUST be created for:
- Chat API (endpoints for sending messages and retrieving conversations)
- Agent behavior (prompt design, tool selection, error handling)
- MCP tools (tool definitions for add, list, update, complete, delete)
- Conversation persistence (data model for conversations and messages)

No implementation may begin before the corresponding plan is approved.

## Technical and Security Constraints

**Technology Stack:**
- Frontend: OpenAI ChatKit
- Backend: Python FastAPI (stateless)
- AI Layer: OpenAI Agents SDK
- MCP Layer: Official MCP SDK
- ORM: SQLModel
- Database: Neon Serverless PostgreSQL
- Authentication: Better Auth (JWT-based)
- API Communication: JSON over HTTP
- Authorization: Bearer JWT tokens only

**Security Constraints:**
- All API routes require a valid JWT; requests without or with invalid
  tokens MUST return 401 Unauthorized
- Users may only access their own tasks and conversations
- MCP tools MUST receive authenticated user ID from verified JWT, never
  from client-provided parameters
- JWT expiry MUST be enforced
- No sensitive secrets hardcoded in source code; use `.env` files
- Rate limiting SHOULD be applied to auth and chat endpoints

## Development Workflow and Process Constraints

**Process Order:**
1. `sp.constitution` — establish principles (this document)
2. `sp.specify` — create feature specifications
3. `sp.plan` — generate architecture and implementation plans
4. `sp.tasks` — break plans into testable tasks
5. `sp.implement` — execute tasks via specialized agents

**Required Specs (Phase-3):**
- Chat API specification
- Agent behavior specification
- MCP tools specification
- Conversation persistence specification

**Functional Requirements:**
- Natural language support for: add task, list tasks, update task,
  complete task, delete task
- Persistent conversations with message history
- Multi-user support with strict data isolation
- Graceful error handling with user-friendly confirmations
- Agent MUST provide clear feedback for ambiguous or failed operations

**Agent Usage Policy:**
- Auth Agent: authentication flows, JWT verification, session management
- Backend Agent: FastAPI endpoints, Chat API, agent orchestration
- Database Agent: schema design, migrations, conversation/message models
- Frontend Agent: OpenAI ChatKit integration and UI configuration

## Governance

This constitution supersedes all other project practices. Amendments
require documentation and approval via the `sp.constitution` command.
All implementation MUST follow the spec-driven workflow. Compliance with
the technology stack constraints is mandatory. Process constraints MUST
be followed (no implementation before plan approval).

**Version Policy:** Semantic versioning (MAJOR.MINOR.PATCH).
- MAJOR: backward-incompatible principle removals or redefinitions
- MINOR: new principle or section added, materially expanded guidance
- PATCH: clarifications, wording, typo fixes

**Success Criteria:**
- Tasks are fully manageable via natural language conversation
- Agent correctly uses MCP tools for all task operations
- Backend remains stateless; conversations persist in the database
- System is secure, multi-user, with strict data isolation
- Entire system can be regenerated from specs and plans alone
- Hackathon reviewers can clearly evaluate each phase and decision

**Version**: 2.0.0 | **Ratified**: TODO(RATIFICATION_DATE): Original adoption date unknown | **Last Amended**: 2026-02-09
