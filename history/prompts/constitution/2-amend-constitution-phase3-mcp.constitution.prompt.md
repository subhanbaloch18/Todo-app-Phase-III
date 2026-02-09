---
id: 2
title: Amend Constitution for Phase-3 MCP Architecture
stage: constitution
date: 2026-02-09
surface: agent
model: Claude Opus 4.6
feature: none
branch: main
user: S.A COMPUTER
command: /sp.constitution
labels: [constitution, phase-3, mcp, openai-agents-sdk, chatkit]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - none
---

## Prompt

/sp.constitution

Project: Todo Full-Stack Web Application (Hackathon-2 Phase-3)

Objective:
Extend the authenticated Todo web app into an AI-powered conversational system using MCP architecture. Users must manage tasks through natural language while maintaining a stateless backend and persistent database storage.

Development Philosophy:
- Spec-driven development only
- Agentic Dev Stack workflow enforced
- No manual coding
- Architecture defined before implementation
- Process quality equals output quality

Core Principles:
- AI interaction layer via OpenAI Agents SDK
- All task operations executed through MCP tools
- Stateless FastAPI backend
- Conversation and message persistence in database
- Strict separation of frontend, agent, MCP, and database layers
- Reproducibility from specs alone

Technical Stack:
- Frontend: OpenAI ChatKit
- Backend: FastAPI (Python)
- AI: OpenAI Agents SDK
- MCP: Official MCP SDK
- ORM: SQLModel
- Database: Neon PostgreSQL
- Auth: Better Auth (JWT-based)

Security Rules:
- All endpoints require valid JWT
- Users access only their own tasks and conversations
- MCP tools enforce user-level isolation
- No hardcoded secrets

Functional Scope:
- Natural language support for:
  - Add task
  - List tasks
  - Update task
  - Complete task
  - Delete task
- Persistent conversations
- Multi-user support
- Graceful error handling and confirmations

Process Rules:
- Follow order: sp.constitution → sp.specify → sp.plan
- Separate specs required for:
  - Chat API
  - Agent behavior
  - MCP tools
  - Conversation persistence
- No implementation before plan approval

Success Criteria:
- Tasks fully managed via natural language
- Agent uses MCP tools correctly
- Stateless backend with persistent conversations
- Secure, multi-user system
- Entire system regenerable from specs

## Response snapshot

Constitution amended from v1.0.0 to v2.0.0 (MAJOR bump). Key changes:
- Added 2 new principles: "AI interaction via MCP architecture" and "Stateless backend with persistent conversations"
- Updated "Security by design" to include MCP tool isolation and conversation data
- Updated "Clear separation of concerns" to define 4 layers (Frontend/Backend/Agent+MCP/Database)
- Updated "Agentic Dev Stack workflow" to require 4 separate specs (Chat API, Agent behavior, MCP tools, Conversation persistence)
- Technology stack updated: Next.js replaced with OpenAI ChatKit, added OpenAI Agents SDK and MCP SDK
- Success criteria updated to reflect natural language task management and MCP tool correctness

Sync Impact Report included as HTML comment at top of constitution file. Templates reviewed; spec and tasks templates are generic and need no changes. Plan template Constitution Check gates will be populated when plan is generated.

## Outcome

- ✅ Impact: Constitution v2.0.0 establishes Phase-3 MCP architecture principles and constraints
- 🧪 Tests: None needed for constitution update
- 📁 Files: Updated .specify/memory/constitution.md (v1.0.0 → v2.0.0)
- 🔁 Next prompts: Run sp.specify for each of the 4 required spec areas (Chat API, Agent behavior, MCP tools, Conversation persistence)
- 🧠 Reflection: MAJOR version bump justified by fundamental architecture change (adding AI/MCP layer, changing frontend tech). All 8 principles are declarative and testable.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): PASS - no unresolved placeholders except intentional RATIFICATION_DATE TODO carried from v1.0.0
- Prompt variant (if applicable): Standard constitution amendment
- Next experiment (smallest change to try): Begin sp.specify for Chat API specification
