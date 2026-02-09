---
id: 2
title: Agent MCP Behavior Plan
stage: plan
date: 2026-02-09
surface: agent
model: claude-opus-4-6
feature: agent-mcp-behavior
branch: main
user: S.A COMPUTER
command: /sp.plan
labels: ["plan", "agent", "mcp", "behavior", "tools", "hardening"]
links:
  spec: specs/005-agent-mcp-behavior/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/005-agent-mcp-behavior/plan.md
  - specs/005-agent-mcp-behavior/research.md
  - specs/005-agent-mcp-behavior/data-model.md
  - specs/005-agent-mcp-behavior/contracts/mcp-tools.md
  - specs/005-agent-mcp-behavior/quickstart.md
tests:
  - null
---

## Prompt

/sp.plan

1. Setup MCP server
2. Implement 5 task tools
3. Enforce user validation
4. Configure OpenAI Agent
5. Register MCP tools
6. Connect agent to chat endpoint
7. Return tool_calls
8. Test all NL commands

## Response snapshot

Generated implementation plan for Spec-005 (Agent + MCP Behavior Layer). Gap analysis identified that the Spec-004 implementation already provides a working MCP server, agent service, and chat routes. The plan focuses on hardening: (1) structured JSON tool responses with status/message/data format, (2) enhanced system prompt with 8 behavioral rules for 90%+ intent recognition, (3) input validation with title (200 char) and description (2000 char) limits, (4) centralized tool invocation logging with sanitized inputs, (5) standardized error format. Constitution check: 8/8 PASS. Created 5 artifacts: research.md (6 decisions), data-model.md (2 entities, no DB changes), contracts/mcp-tools.md (5 tool contracts + system prompt + logging format), quickstart.md (6 test scenarios), plan.md (4 phases, 13 tasks).

## Outcome

- Impact: Complete implementation plan for hardening agent behavior layer with production-quality tool responses, validation, and logging
- Tests: 6 verification test scenarios defined in quickstart.md
- Files: 5 files created (plan.md, research.md, data-model.md, contracts/mcp-tools.md, quickstart.md)
- Next prompts: /sp.tasks to generate executable task breakdown, /sp.implement to execute
- Reflection: Plan correctly identifies that Spec-004 infrastructure exists and scopes work to enhancement-only (2 files modified, 0 new files). This prevents duplicate implementation.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Constitution check 8/8 PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): null
