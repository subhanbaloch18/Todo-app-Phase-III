---
id: 2
title: Production Hardening Plan
stage: plan
date: 2026-02-09
surface: agent
model: claude-opus-4-6
feature: production-hardening
branch: main
user: S.A COMPUTER
command: /sp.plan
labels: ["plan", "production", "hardening", "error-handling", "logging", "rate-limiting"]
links:
  spec: specs/006-production-hardening/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/006-production-hardening/plan.md
  - specs/006-production-hardening/research.md
  - specs/006-production-hardening/data-model.md
  - specs/006-production-hardening/contracts/error-response.md
  - specs/006-production-hardening/quickstart.md
tests:
  - null
---

## Prompt

/sp.plan

1. Implement global exception handlers
2. Standardize API error schema
3. Add structured logging
4. Log MCP tool calls
5. Enforce rate limiting
6. Remove debug mode
7. Validate stateless architecture
8. Test restart safety

## Response snapshot

Generated implementation plan for Spec-006 (Production Hardening + Reliability Layer). Gap analysis identified: no global exception handlers (only per-route HTTPException), no request logging middleware, inconsistent error response format, rate limiting only on auth (not chat), missing production config flags. Plan creates 7 phases with 17 tasks modifying 4 existing files + 1 new schema file. Key decisions: flat error format {status_code, error, message}, FastAPI exception handlers for 4 exception types, @app.middleware("http") for request logging, slowapi JWT-based per-user key function for chat rate limiting. Constitution check 8/8 PASS.

## Outcome

- Impact: Complete plan for production hardening covering error handling, logging, rate limiting, and production config
- Tests: 7 verification scenarios in quickstart.md
- Files: 5 files created (plan.md, research.md, data-model.md, contracts/error-response.md, quickstart.md)
- Next prompts: /sp.tasks to generate task breakdown, /sp.implement to execute
- Reflection: Good gap analysis identified that tool logging (FR-004) is already done from Spec-005 — no duplicate work. Rate limiter already partially exists (auth routes) so we extend rather than rebuild.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): Constitution check 8/8 PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): null
