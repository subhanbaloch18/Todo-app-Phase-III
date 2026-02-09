---
id: 2
title: Chat API Frontend Implementation Plan
stage: plan
date: 2026-02-09
surface: agent
model: Claude Opus 4.6
feature: chat-api-frontend
branch: 004-chat-api-frontend
user: S.A COMPUTER
command: /sp.plan
labels: [plan, chat-api, mcp, openai-agents, chatkit, phase-3]
links:
  spec: specs/004-chat-api-frontend/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/004-chat-api-frontend/plan.md
  - specs/004-chat-api-frontend/research.md
  - specs/004-chat-api-frontend/data-model.md
  - specs/004-chat-api-frontend/quickstart.md
  - specs/004-chat-api-frontend/contracts/chat-api.yaml
  - CLAUDE.md
tests:
  - none
---

## Prompt

/sp.plan

Spec-4 Implementation Plan

1. Database Layer
- Create Conversation and Message models
- Add relationships and migrations

2. Chat API
- Implement POST /api/{user_id}/chat
- Add JWT validation
- Enforce user ownership
- Validate request schema

3. Stateless Execution Flow
- Fetch conversation history
- Store user message
- Run Agent with history
- Store assistant response
- Return structured response

4. Frontend Integration
- Connect ChatKit to chat endpoint
- Manage conversation_id lifecycle
- Render responses and handle errors

5. Validation & Testing
- Test multi-user isolation
- Test JWT enforcement
- Test conversation persistence

## Response snapshot

Generated full implementation plan for Chat API & Frontend Integration Layer (004-chat-api-frontend). Artifacts created:

1. **research.md** — 6 research decisions covering OpenAI Agents SDK integration (R1), MCP server pattern (R2), user context passing (R3), ChatKit frontend (R4), history reconstruction (R5), and database models (R6).

2. **data-model.md** — Conversation and Message entities with UUID PKs, foreign keys to users table, indexes on user_id/conversation_id/created_at, and ER diagram.

3. **contracts/chat-api.yaml** — OpenAPI 3.1 specification with 3 endpoints: POST /api/{user_id}/chat, GET /api/{user_id}/conversations, GET /api/{user_id}/conversations/{conversation_id}/messages. Full request/response schemas including ChatRequest, ChatResponse, ToolCall, ErrorResponse.

4. **quickstart.md** — Step-by-step setup guide for backend (openai-agents, mcp, models, routes) and frontend (@openai/chatkit-react, ChatKit script, /chat page).

5. **plan.md** — 7-phase implementation plan: Database Layer → Schemas & Services → MCP Tools → Agent Service → Chat API Route → Frontend Integration → Configuration & Wiring. Constitution check passes all 8 gates. Agent coordination table assigns DB Agent, Backend Agent, and Frontend Agent to respective phases.

CLAUDE.md updated with new technologies (openai-agents, mcp, @openai/chatkit-react).

## Outcome

- ✅ Impact: Complete implementation plan with all Phase 0 and Phase 1 artifacts
- 🧪 Tests: None (planning phase)
- 📁 Files: Created plan.md, research.md, data-model.md, quickstart.md, contracts/chat-api.yaml; updated CLAUDE.md
- 🔁 Next prompts: Run /sp.tasks to generate task breakdown, then /sp.implement
- 🧠 Reflection: Research phase resolved all technology choices (OpenAI Agents SDK, MCP, ChatKit). The stateless backend requirement drove the decision to use manual history management over SDK sessions. All constitution gates pass.

## Evaluation notes (flywheel)

- Failure modes observed: setup-plan.sh and update-agent-context.sh failed due to git repo having no initial commit (orphan HEAD at parent level). Worked around by manual artifact creation.
- Graders run and results (PASS/FAIL): PASS - constitution check 8/8 gates pass, all NEEDS CLARIFICATION resolved in research
- Prompt variant (if applicable): Standard plan generation with parallel research agents
- Next experiment (smallest change to try): Proceed to /sp.tasks for task breakdown
