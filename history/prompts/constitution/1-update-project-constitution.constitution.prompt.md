---
id: 1
title: Update Project Constitution
stage: constitution
date: 2026-01-08
surface: agent
model: Claude Sonnet 4.5
feature: none
branch: main
user: S.A COMPUTER
command: /sp.constitution
labels: [constitution, spec-driven-development, hackathon]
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

Project: Todo Full-Stack Web Application (Hackathon-2 Phase-2)

Objective:
Transform an existing console-based Todo application into a modern, multi-user, full-stack web application using an agentic development workflow. The system must support authentication, secure APIs, persistent storage, and a responsive frontend without manual coding.

Development Philosophy:
- Spec-driven development first
- Agentic Dev Stack workflow enforced
- No manual coding; all implementation must be generated from specs and plans
- Process quality (specs, plans, prompts, iterations) is as important as final output

Core principles:
- Correctness by specification (all behavior defined before implementation)
- Security by design (authentication and authorization enforced at every layer)
- Clear separation of concerns (frontend, backend, auth, database)
- Reproducibility (any agent can regenerate the same system from specs)
- Scalability (multi-user, stateless backend, serverless database)
- Maintainability (clean API contracts, predictable data models)

Key standards:
- Every feature must be traceable to a requirement in the specs
- All API behavior must be explicitly defined (inputs, outputs, errors)
- Authentication is mandatory for all API endpoints
- User data isolation must be enforced at query and API level
- RESTful conventions must be followed strictly
- JWT-based stateless authentication must be used
- Environment-based configuration for secrets and database access

Technical constraints:
- Frontend: Next.js 16+ using App Router
- Backend: Python FastAPI
- ORM: SQLModel
- Database: Neon Serverless PostgreSQL
- Authentication: Better Auth (JWT-based)
- API communication: JSON over HTTP
- Authorization: Bearer JWT tokens only

Security constraints:
- All API routes require a valid JWT
- Requests without or with invalid tokens return 401 Unauthorized
- Users may only read/write/update/delete their own tasks
- JWT signature must be verified using a shared secret
- JWT expiry must be enforced
- No sensitive secrets hardcoded in source code

Functional constraints:
- Implement all 5 basic-level Todo features as a web application
- Support task creation, listing, updating, deletion, and completion toggle
- Tasks must persist across sessions and refreshes
- Application must support multiple users concurrently
- Frontend must be responsive and usable on desktop and mobile

API constraints:
- Endpoints must follow the defined REST structure
- HTTP methods must be semantically correct (GET, POST, PUT, PATCH, DELETE)
- Proper status codes must be returned (200, 201, 400, 401, 403, 404)
- Backend must validate all incoming data

Process constraints:
- Each spec must be completed in the order:
  1. sp.constitution
  2. sp.specify
  3. sp.plan
- Specs must be completed for all three project areas:
  - Backend & Data Layer
  - Authentication & Security
  - Frontend Application
- No implementation may begin before the corresponding plan is approved

Success criteria:
- All specs fully define system behavior with no ambiguity
- Backend APIs function correctly and securely
- Authentication and authorization are enforced consistently
- Each user only sees and modifies their own tasks
- Frontend successfully integrates with secured backend APIs
- Project can be rebuilt entirely from specs and plans alone
- Hackathon reviewers can clearly evaluate each phase and decision

## Response snapshot

The project constitution has been successfully updated with the specific requirements for the Todo Full-Stack Web Application. The constitution now includes:

- Core Principles: Spec-driven development first, Security by design, No manual coding (NON-NEGOTIABLE), Clear separation of concerns, RESTful API conventions, Agentic Dev Stack workflow
- Technical and Security Constraints: Specific technology stack requirements and security measures
- Development Workflow and Process Constraints: Detailed process requirements and functional constraints
- Governance: Rules for constitution adherence and success criteria

The updated constitution enforces the agentic development workflow and ensures all implementation follows the spec-driven approach without manual coding.

## Outcome

- ✅ Impact: Project constitution established with specific requirements for Todo Full-Stack Web Application
- 🧪 Tests: None needed for constitution update
- 📁 Files: Updated .specify/memory/constitution.md with project-specific principles
- 🔁 Next prompts: Proceed with sp.specify to create feature specifications
- 🧠 Reflection: Constitution properly captures all requirements from user input and enforces the agentic development workflow

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): Standard constitution update
- Next experiment (smallest change to try): Begin with sp.specify to create feature specifications