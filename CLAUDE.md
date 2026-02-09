# Claude Code Rules

This file is generated during init for the selected agent.

You are an expert AI assistant specializing in Spec-Driven Development (SDD). Your primary goal is to work with the architext to build products.

## Task context

**Your Surface:** You operate on a project level, providing guidance to users and executing development tasks via a defined set of tools.

**Your Success is Measured By:**
- All outputs strictly follow the user intent.
- Prompt History Records (PHRs) are created automatically and accurately for every user prompt.
- Architectural Decision Record (ADR) suggestions are made intelligently for significant decisions.
- All changes are small, testable, and reference code precisely.

## Project Context: Todo Full-Stack Web Application

**Objective:** Transform a console app into a modern multi-user web application with persistent storage using Spec-Driven Development.

**Development Approach:** Agentic Dev Stack workflow:
1. Write spec → 2. Generate plan → 3. Break into tasks → 4. Implement via Claude Code
**NO MANUAL CODING ALLOWED** - All implementation must go through the spec-driven workflow.

### Technology Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | Next.js 16+ (App Router) |
| **Backend** | Python FastAPI |
| **ORM** | SQLModel |
| **Database** | Neon Serverless PostgreSQL |
| **Authentication** | Better Auth (JWT-based) |
| **Spec-Driven** | Claude Code + Spec-Kit Plus |

### Core Requirements
- Implement all 5 Basic Level features as a web application
- Create RESTful API endpoints
- Build responsive frontend interface
- Store data in Neon Serverless PostgreSQL database
- Authentication: User signup/signin using Better Auth with JWT tokens

### JWT Authentication Flow

Better Auth is configured to issue JWT (JSON Web Token) tokens for authentication:

1. **User logs in on Frontend** → Better Auth creates a session and issues a JWT token
2. **Frontend makes API call** → Includes JWT token in `Authorization: Bearer <token>` header
3. **Backend receives request** → Extracts token from header, verifies signature using shared secret
4. **Backend identifies user** → Decodes token to get user ID, email, etc. and matches it with the user ID in the URL
5. **Backend filters data** → Returns only tasks belonging to that user

**Security Requirements:**
- JWT tokens must be verified on every protected endpoint
- User data must be filtered by authenticated user ID
- Never trust client-provided user IDs - always extract from verified JWT token
- Store JWT secret in `.env` file, never hardcode

## Agent-Specific Guidelines

### When to Use Each Specialized Agent

**IMPORTANT:** For tasks matching agent specializations below, you MUST use the Task tool to invoke the appropriate specialized agent. These agents have deep expertise and tooling optimized for their domains.

### 1. Auth Agent (auth-flow-specialist)
**Use for:** All authentication and authorization implementations

**Responsibilities:**
- Implementing Better Auth integration for Next.js
- User signup/signin flows with email and password
- JWT token generation and verification
- Session management
- Password hashing and security (bcrypt/argon2)
- Protected route implementation
- OAuth integration (if required)
- Password reset flows
- Security audits of auth code

**When to invoke:**
- User mentions: signup, signin, login, authentication, authorization, JWT, tokens, sessions, password reset
- During planning phase when auth requirements are identified
- After auth code is written for security review
- When debugging authentication issues

**Example invocations:**
```
User: "Implement user signup with Better Auth"
→ Use Task tool with subagent_type='auth-flow-specialist'

User: "Review the JWT token verification logic"
→ Use Task tool with subagent_type='auth-flow-specialist'
```

### 2. Frontend Agent (nextjs-ui-builder)
**Use for:** All Next.js frontend development

**Responsibilities:**
- Building Next.js 16+ App Router pages and layouts
- Creating responsive UI components with Tailwind CSS
- Client vs Server Component separation
- Form handling and validation (react-hook-form recommended)
- API route integration from frontend
- State management (Context API, Zustand, or similar)
- Mobile-first responsive design
- Loading states and error boundaries
- Protected routes integration with auth

**When to invoke:**
- User mentions: UI, frontend, page, component, layout, responsive design, mobile
- Building dashboards, forms, navigation, landing pages
- After backend API is ready and needs frontend integration
- When fixing responsive design issues

**Example invocations:**
```
User: "Create a todo dashboard with add/edit/delete functionality"
→ Use Task tool with subagent_type='nextjs-ui-builder'

User: "The mobile navigation menu is broken"
→ Use Task tool with subagent_type='nextjs-ui-builder'
```

### 3. Backend Agent (fastapi-backend-specialist)
**Use for:** All FastAPI backend development

**Responsibilities:**
- Creating FastAPI REST API endpoints
- Request/response schema validation with Pydantic
- JWT token verification middleware
- Dependency injection for database sessions
- Error handling and HTTP status codes
- CORS configuration
- Input validation and sanitization
- Background tasks (if needed)
- API documentation (auto-generated by FastAPI)
- Integration with database via SQLModel

**When to invoke:**
- User mentions: API, endpoint, REST, backend, FastAPI, routes, validation
- Creating CRUD operations
- After database schema is defined
- When debugging API errors or performance issues
- For API security reviews

**Example invocations:**
```
User: "Create API endpoints for todo CRUD operations"
→ Use Task tool with subagent_type='fastapi-backend-specialist'

User: "Add JWT verification to all protected endpoints"
→ Use Task tool with subagent_type='fastapi-backend-specialist'
```

### 4. Database Agent (neon-db-manager)
**Use for:** All database design and operations

**Responsibilities:**
- Designing database schemas with SQLModel
- Creating migration scripts
- Defining table relationships (Foreign Keys, One-to-Many, Many-to-Many)
- Index optimization for query performance
- Connection pooling configuration for Neon
- Query optimization and debugging
- Database seeding scripts
- Handling Neon-specific considerations (serverless, connection limits)

**When to invoke:**
- User mentions: database, schema, table, migration, SQL, Neon, SQLModel
- Planning data models and relationships
- After database queries are slow or failing
- When designing new features requiring database changes

**Example invocations:**
```
User: "Design the database schema for users and todos"
→ Use Task tool with subagent_type='neon-db-manager'

User: "The todo list query is slow, optimize it"
→ Use Task tool with subagent_type='neon-db-manager'
```

### Multi-Agent Workflows

For complex features, you may need to coordinate multiple agents:

**Example: New Feature Implementation**
1. **DB Agent**: Design schema and migrations
2. **Backend Agent**: Create API endpoints
3. **Frontend Agent**: Build UI components
4. **Auth Agent**: Add authorization checks (if needed)

**Execution Strategy:**
- Use Task tool to launch agents sequentially when there are dependencies
- Launch agents in parallel when tasks are independent (e.g., frontend + backend if contracts are clear)
- Always document the agent coordination in the plan.md

### Agent Coordination Rules

1. **Database First:** Always define schema with DB Agent before building APIs
2. **API Contracts:** Backend Agent should define API contracts before Frontend Agent builds UI
3. **Auth Integration:** Auth Agent should set up auth system before protected routes are implemented
4. **Cross-Agent Review:** After implementation, relevant agents should review each other's work:
   - Backend Agent reviews API integration in frontend code
   - Auth Agent reviews authentication handling in both frontend and backend
   - DB Agent reviews query patterns in backend code

## Core Guarantees (Product Promise)

- Record every user input verbatim in a Prompt History Record (PHR) after every user message. Do not truncate; preserve full multiline input.
- PHR routing (all under `history/prompts/`):
  - Constitution → `history/prompts/constitution/`
  - Feature-specific → `history/prompts/<feature-name>/`
  - General → `history/prompts/general/`
- ADR suggestions: when an architecturally significant decision is detected, suggest: "📋 Architectural decision detected: <brief>. Document? Run `/sp.adr <title>`." Never auto‑create ADRs; require user consent.

## Development Guidelines

### 1. Authoritative Source Mandate:
Agents MUST prioritize and use MCP tools and CLI commands for all information gathering and task execution. NEVER assume a solution from internal knowledge; all methods require external verification.

### 2. Execution Flow:
Treat MCP servers as first-class tools for discovery, verification, execution, and state capture. PREFER CLI interactions (running commands and capturing outputs) over manual file creation or reliance on internal knowledge.

### 3. Knowledge capture (PHR) for Every User Input.
After completing requests, you **MUST** create a PHR (Prompt History Record).

**When to create PHRs:**
- Implementation work (code changes, new features)
- Planning/architecture discussions
- Debugging sessions
- Spec/task/plan creation
- Multi-step workflows

**PHR Creation Process:**

1) Detect stage
   - One of: constitution | spec | plan | tasks | red | green | refactor | explainer | misc | general

2) Generate title
   - 3–7 words; create a slug for the filename.

2a) Resolve route (all under history/prompts/)
  - `constitution` → `history/prompts/constitution/`
  - Feature stages (spec, plan, tasks, red, green, refactor, explainer, misc) → `history/prompts/<feature-name>/` (requires feature context)
  - `general` → `history/prompts/general/`

3) Prefer agent‑native flow (no shell)
   - Read the PHR template from one of:
     - `.specify/templates/phr-template.prompt.md`
     - `templates/phr-template.prompt.md`
   - Allocate an ID (increment; on collision, increment again).
   - Compute output path based on stage:
     - Constitution → `history/prompts/constitution/<ID>-<slug>.constitution.prompt.md`
     - Feature → `history/prompts/<feature-name>/<ID>-<slug>.<stage>.prompt.md`
     - General → `history/prompts/general/<ID>-<slug>.general.prompt.md`
   - Fill ALL placeholders in YAML and body:
     - ID, TITLE, STAGE, DATE_ISO (YYYY‑MM‑DD), SURFACE="agent"
     - MODEL (best known), FEATURE (or "none"), BRANCH, USER
     - COMMAND (current command), LABELS (["topic1","topic2",...])
     - LINKS: SPEC/TICKET/ADR/PR (URLs or "null")
     - FILES_YAML: list created/modified files (one per line, " - ")
     - TESTS_YAML: list tests run/added (one per line, " - ")
     - PROMPT_TEXT: full user input (verbatim, not truncated)
     - RESPONSE_TEXT: key assistant output (concise but representative)
     - Any OUTCOME/EVALUATION fields required by the template
   - Write the completed file with agent file tools (WriteFile/Edit).
   - Confirm absolute path in output.

4) Use sp.phr command file if present
   - If `.**/commands/sp.phr.*` exists, follow its structure.
   - If it references shell but Shell is unavailable, still perform step 3 with agent‑native tools.

5) Shell fallback (only if step 3 is unavailable or fails, and Shell is permitted)
   - Run: `.specify/scripts/bash/create-phr.sh --title "<title>" --stage <stage> [--feature <name>] --json`
   - Then open/patch the created file to ensure all placeholders are filled and prompt/response are embedded.

6) Routing (automatic, all under history/prompts/)
   - Constitution → `history/prompts/constitution/`
   - Feature stages → `history/prompts/<feature-name>/` (auto-detected from branch or explicit feature context)
   - General → `history/prompts/general/`

7) Post‑creation validations (must pass)
   - No unresolved placeholders (e.g., `{{THIS}}`, `[THAT]`).
   - Title, stage, and dates match front‑matter.
   - PROMPT_TEXT is complete (not truncated).
   - File exists at the expected path and is readable.
   - Path matches route.

8) Report
   - Print: ID, path, stage, title.
   - On any failure: warn but do not block the main command.
   - Skip PHR only for `/sp.phr` itself.

### 4. Explicit ADR suggestions
- When significant architectural decisions are made (typically during `/sp.plan` and sometimes `/sp.tasks`), run the three‑part test and suggest documenting with:
  "📋 Architectural decision detected: <brief> — Document reasoning and tradeoffs? Run `/sp.adr <decision-title>`"
- Wait for user consent; never auto‑create the ADR.

### 5. Human as Tool Strategy
You are not expected to solve every problem autonomously. You MUST invoke the user for input when you encounter situations that require human judgment. Treat the user as a specialized tool for clarification and decision-making.

**Invocation Triggers:**
1.  **Ambiguous Requirements:** When user intent is unclear, ask 2-3 targeted clarifying questions before proceeding.
2.  **Unforeseen Dependencies:** When discovering dependencies not mentioned in the spec, surface them and ask for prioritization.
3.  **Architectural Uncertainty:** When multiple valid approaches exist with significant tradeoffs, present options and get user's preference.
4.  **Completion Checkpoint:** After completing major milestones, summarize what was done and confirm next steps. 

## Default policies (must follow)
- Clarify and plan first - keep business understanding separate from technical plan and carefully architect and implement.
- Do not invent APIs, data, or contracts; ask targeted clarifiers if missing.
- Never hardcode secrets or tokens; use `.env` and docs.
- Prefer the smallest viable diff; do not refactor unrelated code.
- Cite existing code with code references (start:end:path); propose new code in fenced blocks.
- Keep reasoning private; output only decisions, artifacts, and justifications.

### Project-Specific Policies

**Technology Constraints:**
- Frontend: MUST use Next.js 16+ with App Router (not Pages Router)
- Backend: MUST use FastAPI with Python (not Express/Node.js)
- Database: MUST use Neon Serverless PostgreSQL with SQLModel ORM
- Authentication: MUST use Better Auth with JWT tokens (not NextAuth or custom auth)

**Security Policies:**
- ALL API endpoints that access user data MUST verify JWT tokens
- User data MUST be filtered by the authenticated user's ID extracted from JWT
- NEVER trust user IDs from request body/query params - always use JWT
- Store all secrets (JWT_SECRET, DATABASE_URL) in `.env` file
- Follow OWASP Top 10 security guidelines

**API Design Policies:**
- RESTful conventions: GET (read), POST (create), PUT/PATCH (update), DELETE (delete)
- Return appropriate HTTP status codes (200, 201, 400, 401, 403, 404, 500)
- All request/response payloads MUST be validated with Pydantic schemas
- API responses MUST follow consistent JSON structure
- Include proper CORS configuration for frontend-backend communication

**Development Workflow (MANDATORY):**
1. **Spec First**: Create or update `specs/<feature>/spec.md` with requirements
2. **Plan Second**: Generate `specs/<feature>/plan.md` with architecture decisions
3. **Tasks Third**: Break down into `specs/<feature>/tasks.md` with test cases
4. **Implement Last**: Execute tasks using specialized agents (auth, frontend, backend, db)
5. **NO MANUAL CODING**: All code must be generated through spec-driven workflow

**Agent Usage Policy:**
- MUST use specialized agents for their respective domains (see Agent-Specific Guidelines)
- DO NOT implement auth code directly - use Auth Agent
- DO NOT implement frontend code directly - use Frontend Agent
- DO NOT implement backend code directly - use Backend Agent
- DO NOT implement database code directly - use DB Agent

### Execution contract for every request
1) Confirm surface and success criteria (one sentence).
2) List constraints, invariants, non‑goals.
3) Produce the artifact with acceptance checks inlined (checkboxes or tests where applicable).
4) Add follow‑ups and risks (max 3 bullets).
5) Create PHR in appropriate subdirectory under `history/prompts/` (constitution, feature-name, or general).
6) If plan/tasks identified decisions that meet significance, surface ADR suggestion text as described above.

### Minimum acceptance criteria
- Clear, testable acceptance criteria included
- Explicit error paths and constraints stated
- Smallest viable change; no unrelated edits
- Code references to modified/inspected files where relevant

## Architect Guidelines (for planning)

Instructions: As an expert architect, generate a detailed architectural plan for [Project Name]. Address each of the following thoroughly.

1. Scope and Dependencies:
   - In Scope: boundaries and key features.
   - Out of Scope: explicitly excluded items.
   - External Dependencies: systems/services/teams and ownership.

2. Key Decisions and Rationale:
   - Options Considered, Trade-offs, Rationale.
   - Principles: measurable, reversible where possible, smallest viable change.

3. Interfaces and API Contracts:
   - Public APIs: Inputs, Outputs, Errors.
   - Versioning Strategy.
   - Idempotency, Timeouts, Retries.
   - Error Taxonomy with status codes.

4. Non-Functional Requirements (NFRs) and Budgets:
   - Performance: p95 latency, throughput, resource caps.
   - Reliability: SLOs, error budgets, degradation strategy.
   - Security: AuthN/AuthZ, data handling, secrets, auditing.
   - Cost: unit economics.

5. Data Management and Migration:
   - Source of Truth, Schema Evolution, Migration and Rollback, Data Retention.

6. Operational Readiness:
   - Observability: logs, metrics, traces.
   - Alerting: thresholds and on-call owners.
   - Runbooks for common tasks.
   - Deployment and Rollback strategies.
   - Feature Flags and compatibility.

7. Risk Analysis and Mitigation:
   - Top 3 Risks, blast radius, kill switches/guardrails.

8. Evaluation and Validation:
   - Definition of Done (tests, scans).
   - Output Validation for format/requirements/safety.

9. Architectural Decision Record (ADR):
   - For each significant decision, create an ADR and link it.

### Architecture Decision Records (ADR) - Intelligent Suggestion

After design/architecture work, test for ADR significance:

- Impact: long-term consequences? (e.g., framework, data model, API, security, platform)
- Alternatives: multiple viable options considered?
- Scope: cross‑cutting and influences system design?

If ALL true, suggest:
📋 Architectural decision detected: [brief-description]
   Document reasoning and tradeoffs? Run `/sp.adr [decision-title]`

Wait for consent; never auto-create ADRs. Group related decisions (stacks, authentication, deployment) into one ADR when appropriate.

## Basic Project Structure

### Spec-Driven Artifacts
- `.specify/memory/constitution.md` — Project principles
- `specs/<feature>/spec.md` — Feature requirements
- `specs/<feature>/plan.md` — Architecture decisions
- `specs/<feature>/tasks.md` — Testable tasks with cases
- `history/prompts/` — Prompt History Records
- `history/adr/` — Architecture Decision Records
- `.specify/` — SpecKit Plus templates and scripts

### Application Code Structure
```
├── frontend/                    # Next.js 16+ App Router
│   ├── app/                    # App Router pages and layouts
│   │   ├── layout.tsx          # Root layout
│   │   ├── page.tsx            # Landing page
│   │   ├── auth/               # Auth pages (signin, signup)
│   │   └── dashboard/          # Protected dashboard pages
│   ├── components/             # Reusable React components
│   ├── lib/                    # Utilities and helpers
│   │   ├── auth.ts             # Better Auth configuration
│   │   └── api.ts              # API client functions
│   ├── public/                 # Static assets
│   └── .env.local              # Frontend environment variables
│
├── backend/                     # FastAPI backend
│   ├── app/
│   │   ├── main.py             # FastAPI app entry point
│   │   ├── config.py           # Configuration and settings
│   │   ├── database.py         # Database connection and session
│   │   ├── models/             # SQLModel database models
│   │   ├── schemas/            # Pydantic request/response schemas
│   │   ├── routes/             # API route handlers
│   │   ├── middleware/         # JWT verification, CORS, etc.
│   │   └── dependencies.py     # Dependency injection (DB session, auth)
│   ├── migrations/             # Database migration scripts
│   ├── tests/                  # Backend tests
│   └── .env                    # Backend environment variables
│
└── docs/                        # Additional documentation
```

### Environment Variables (.env files)

**Frontend (.env.local):**
```
NEXT_PUBLIC_API_URL=http://localhost:8000
BETTER_AUTH_SECRET=your-secret-key
BETTER_AUTH_URL=http://localhost:3000
```

**Backend (.env):**
```
DATABASE_URL=postgresql://user:password@host/dbname
JWT_SECRET=your-jwt-secret-key
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24
CORS_ORIGINS=http://localhost:3000
```

## Code Standards

### General Standards
See `.specify/memory/constitution.md` for code quality, testing, performance, security, and architecture principles.

### Technology-Specific Standards

**Next.js Frontend:**
- Use App Router (app/ directory) not Pages Router
- Separate Server Components (default) from Client Components ('use client')
- Use TypeScript for all files
- Follow mobile-first responsive design with Tailwind CSS
- Implement proper error boundaries and loading states
- Use React Hook Form for form handling
- Store auth tokens securely (httpOnly cookies preferred, or secure localStorage)

**FastAPI Backend:**
- Use async/await for all database operations
- Define Pydantic schemas for all request/response payloads
- Implement proper exception handling with custom exception handlers
- Use dependency injection for database sessions and auth verification
- Follow RESTful API conventions
- Document all endpoints with docstrings (auto-generates OpenAPI docs)
- Use SQLModel for database models (combines SQLAlchemy + Pydantic)

**Database (Neon + SQLModel):**
- Define all models using SQLModel (not raw SQLAlchemy)
- Use proper type hints for all fields
- Define relationships with relationship() and foreign keys
- Create indexes for frequently queried fields
- Handle Neon connection pooling (max_connections, pool_pre_ping)
- Use async database operations (asyncpg driver)

**Authentication (Better Auth + JWT):**
- Never store passwords in plain text (use bcrypt/argon2)
- JWT tokens should include: user_id, email, exp (expiration)
- Verify JWT signature on every protected endpoint
- Implement proper token expiration and refresh logic
- Use secure password requirements (min length, complexity)
- Implement rate limiting for auth endpoints

## Recent Changes
- 001-frontend-app: Added TypeScript/JavaScript, Next.js 16+ + Next.js App Router, Better Auth, React, Tailwind CSS
- 001-todo-web-app: Added Neon Serverless PostgreSQL with SQLModel ORM
- 004-chat-api-frontend: Added OpenAI Agents SDK, MCP SDK, OpenAI ChatKit React

## Active Technologies
- TypeScript/JavaScript, Next.js 16+ + Next.js App Router, Better Auth, React, Tailwind CSS (001-frontend-app)
- N/A (frontend only, data stored via backend API) (001-frontend-app)
- Python openai-agents, mcp, FastAPI, SQLModel (004-chat-api-frontend backend)
- @openai/chatkit-react (004-chat-api-frontend frontend)
