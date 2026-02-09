# Feature Specification: Chat API & Frontend Integration Layer

**Feature Branch**: `004-chat-api-frontend`
**Created**: 2026-02-09
**Status**: Draft
**Input**: User description: "Define a secure, stateless chat API that persists conversation history and integrates the AI backend with the ChatKit frontend."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Send a Chat Message and Receive AI Response (Priority: P1)

An authenticated user opens the chat interface, types a natural language
message (e.g., "Add a task called buy groceries"), and receives an AI
response confirming the action or providing requested information. The
system persists the message and response so the user can see them later.

**Why this priority**: This is the core interaction loop. Without the
ability to send a message and receive an AI response, no other feature
has value. It validates the full request cycle: authentication, message
persistence, agent delegation, and response delivery.

**Independent Test**: Can be fully tested by sending a single message
as an authenticated user and verifying (a) the AI responds, (b) the
message and response are stored, and (c) the conversation ID is returned.

**Acceptance Scenarios**:

1. **Given** an authenticated user with a valid JWT, **When** they send
   a message with no `conversation_id`, **Then** the system creates a
   new conversation, stores the user message, delegates to the agent
   layer, stores the assistant response, and returns the conversation ID,
   response text, and any tool calls made.

2. **Given** an authenticated user with a valid JWT, **When** they send
   a message with an existing `conversation_id` that belongs to them,
   **Then** the system appends the message to that conversation, fetches
   prior history, delegates to the agent layer with context, stores the
   assistant response, and returns the updated conversation.

3. **Given** a user with an expired or invalid JWT, **When** they send
   a message, **Then** the system returns a 401 Unauthorized error
   without creating any database records.

4. **Given** an authenticated user, **When** they send a message with
   a `conversation_id` that belongs to a different user, **Then** the
   system returns a 403 Forbidden error.

---

### User Story 2 - Resume a Previous Conversation (Priority: P2)

An authenticated user returns to the application and sees their previous
conversations. They select one and continue chatting where they left off.
The AI has full context of the prior messages in that conversation.

**Why this priority**: Conversation persistence is the second most
important capability after the core chat loop. Without it, users lose
context every session, severely degrading the experience.

**Independent Test**: Can be tested by creating a conversation with
multiple messages, closing the session, reopening, and verifying the
conversation history is intact and the AI responds with awareness of
prior context.

**Acceptance Scenarios**:

1. **Given** an authenticated user who has at least one prior
   conversation, **When** they send a new message referencing an
   existing `conversation_id`, **Then** the system loads all previous
   messages in that conversation, sends them as context to the agent,
   and the AI response reflects awareness of the full history.

2. **Given** an authenticated user, **When** they view their
   conversations, **Then** the system returns only conversations
   belonging to that user, ordered by most recently updated.

3. **Given** an authenticated user with no prior conversations,
   **When** they view their conversations, **Then** the system returns
   an empty list.

---

### User Story 3 - Frontend Renders Chat in Real Time (Priority: P3)

The frontend (ChatKit) displays the chat interface, sends user messages
to the chat endpoint, and renders AI responses as they arrive. The user
sees a loading indicator while waiting and any tool call results
(e.g., "Task 'buy groceries' created") are displayed clearly.

**Why this priority**: Frontend integration is essential for the
end-to-end user experience but depends on the API (US1) and persistence
(US2) being functional first.

**Independent Test**: Can be tested by verifying the ChatKit frontend
sends a message, displays a loading state, and renders the AI response
and tool call information upon completion.

**Acceptance Scenarios**:

1. **Given** the ChatKit frontend is loaded and the user is
   authenticated, **When** the user types a message and submits,
   **Then** the frontend sends the message to the chat endpoint with
   the JWT in the Authorization header and displays a loading indicator.

2. **Given** the frontend has sent a message, **When** the API returns
   a response, **Then** the frontend renders the assistant's response
   text and any tool call results in the conversation view.

3. **Given** the API returns an error (401, 403, 500), **When** the
   frontend receives the error, **Then** it displays a user-friendly
   error message appropriate to the error type (e.g., "Session expired,
   please sign in again" for 401).

---

### User Story 4 - Stateless Server Behavior (Priority: P4)

The server handles each chat request independently without retaining
any in-memory state between requests. All context is reconstructed from
the database on every request. If the server restarts, no data is lost
and no conversation context is corrupted.

**Why this priority**: Statelessness is a non-functional architectural
requirement that ensures scalability and reliability. It is validated
after the functional stories are working.

**Independent Test**: Can be tested by sending a message, simulating
a server restart, and verifying the next message in the same
conversation still works with full context.

**Acceptance Scenarios**:

1. **Given** a conversation with 5 messages, **When** the server
   process restarts, **Then** the next message in that conversation
   receives a contextually correct AI response based on all 5 prior
   messages.

2. **Given** two concurrent users each in separate conversations,
   **When** both send messages simultaneously, **Then** each receives
   responses scoped to their own conversation with no data leakage.

---

### Edge Cases

- What happens when a user sends an empty message string?
  The system MUST return a 400 Bad Request with a descriptive error.

- What happens when the `conversation_id` does not exist in the database?
  The system MUST return a 404 Not Found error.

- What happens when the message content exceeds the maximum allowed length?
  The system MUST return a 400 Bad Request. Maximum message length is
  4,000 characters (reasonable default for natural language task commands).

- What happens when the agent layer is unavailable or times out?
  The system MUST return a 503 Service Unavailable, store the user
  message (so it is not lost), and allow the user to retry.

- What happens when the `user_id` in the URL path does not match the
  JWT token's user ID?
  The system MUST return a 403 Forbidden error.

- What happens when a conversation has a very long history (100+ messages)?
  The system MUST still function correctly. The agent layer is
  responsible for managing context window limits (truncation or
  summarization); the Chat API sends the full history.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST accept a chat message from an authenticated
  user and return an AI-generated response.
- **FR-002**: System MUST create a new conversation when no
  `conversation_id` is provided in the request.
- **FR-003**: System MUST append messages to an existing conversation
  when a valid `conversation_id` is provided.
- **FR-004**: System MUST persist every user message and assistant
  response in the database immediately upon receipt/generation.
- **FR-005**: System MUST validate that the authenticated user owns
  the referenced conversation before processing.
- **FR-006**: System MUST return the conversation ID, response text,
  and any tool calls in every successful response.
- **FR-007**: System MUST reconstruct conversation context from the
  database on every request (no in-memory conversation state).
- **FR-008**: System MUST require a valid JWT Bearer token on all
  chat endpoints.
- **FR-009**: System MUST verify that the `user_id` in the URL path
  matches the user ID extracted from the JWT token.
- **FR-010**: System MUST return appropriate error codes: 400 for
  invalid input, 401 for missing/invalid JWT, 403 for ownership
  violations, 404 for missing conversations, 503 for agent unavailability.
- **FR-011**: System MUST allow the frontend to list all conversations
  for the authenticated user, ordered by most recently updated.
- **FR-012**: System MUST enforce a maximum message length of 4,000
  characters.
- **FR-013**: The frontend MUST send messages to the chat endpoint
  with the JWT in the Authorization header.
- **FR-014**: The frontend MUST display a loading indicator while
  awaiting a response.
- **FR-015**: The frontend MUST render tool call results alongside
  the assistant response text.

### Key Entities

- **Conversation**: Represents a chat session between a user and the
  AI assistant. Attributes: unique identifier, owning user reference,
  creation timestamp, last-updated timestamp. A conversation contains
  an ordered sequence of messages.

- **Message**: Represents a single exchange within a conversation.
  Attributes: unique identifier, owning user reference, parent
  conversation reference, role (user or assistant), text content,
  creation timestamp. Messages are ordered chronologically within
  their conversation.

### Assumptions

- The agent layer (OpenAI Agents SDK + MCP tools) is specified
  separately and this spec treats it as a black box that accepts
  conversation history and returns a response with optional tool calls.
- Better Auth is already configured and provides JWT tokens; this spec
  does not cover signup/signin flows.
- The existing `users` and `todos` tables from Phase-2 remain
  unchanged; this spec adds `conversations` and `messages` tables.
- The frontend uses OpenAI ChatKit which provides built-in chat UI
  components; this spec covers the integration contract, not ChatKit's
  internal rendering.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can send a natural language message and receive an
  AI response within 10 seconds for 95% of requests.
- **SC-002**: Conversations persist across user sessions — a user who
  returns after closing the browser sees their full chat history.
- **SC-003**: The server retains zero in-memory conversation state;
  a server restart causes no data loss and no context corruption.
- **SC-004**: No user can access another user's conversations or
  messages under any circumstances (100% data isolation).
- **SC-005**: The system correctly returns appropriate error responses
  for all invalid inputs, expired tokens, and ownership violations
  (100% of edge cases handled).
- **SC-006**: The frontend successfully sends messages, displays loading
  states, and renders AI responses including tool call results for
  every successful request.
- **SC-007**: The system supports at least 10 concurrent users each
  in separate conversations without data leakage or degraded
  functionality.
