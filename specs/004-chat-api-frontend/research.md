# Research: Chat API & Frontend Integration Layer

**Feature**: 004-chat-api-frontend
**Date**: 2026-02-09

## R1: OpenAI Agents SDK Integration Pattern

**Decision**: Use `openai-agents` Python package with `Runner.run()` and
manual history management via `result.to_input_list()`.

**Rationale**: The SDK provides native MCP support, built-in tool
calling, and a simple `Runner.run()` API. Manual history management
(rather than session-based) aligns with our stateless backend
requirement — we reconstruct history from the database on each request
rather than relying on SDK-managed sessions.

**Alternatives considered**:
- `Runner.run()` with `SQLiteSession`: Rejected because it stores
  conversation state in a local SQLite file, conflicting with our
  stateless backend principle and Neon PostgreSQL requirement.
- Direct OpenAI API calls: Rejected because the Agents SDK provides
  MCP integration, tool calling, and agent orchestration out of the box.

**Key patterns**:
```python
# Install: pip install openai-agents
from agents import Agent, Runner, function_tool
from agents.mcp import MCPServerStdio

# Agent creation with MCP server
agent = Agent(
    name="TodoAssistant",
    instructions="You help users manage their tasks.",
    mcp_servers=[mcp_server],
)

# Run with manual history (stateless)
result = await Runner.run(agent, messages_from_db)
# result.final_output → assistant response text
# result.new_items → includes ToolCallItem, ToolCallOutputItem
```

## R2: MCP Server for Todo Operations

**Decision**: Use official `mcp` Python package to create an MCP server
with stdio transport, defining tools for add, list, update, complete,
and delete operations.

**Rationale**: The official MCP SDK provides the `@mcp.tool()` decorator
for defining tools with automatic JSON schema generation from type hints.
Stdio transport is appropriate since the MCP server runs as a subprocess
co-located with the FastAPI backend.

**Alternatives considered**:
- `fastmcp` package: Considered but the official SDK is more stable and
  directly supported by the Agents SDK integration.
- SSE transport: Rejected for initial implementation; stdio is simpler
  for co-located processes. Can migrate to SSE later if needed.

**Key patterns**:
```python
# Install: pip install mcp
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("TodoMCP")

@mcp.tool()
def add_task(title: str, description: str = "") -> str:
    """Add a new task for the user."""
    # user_id injected via context
    ...
```

## R3: User Context Passing to MCP Tools

**Decision**: Pass `user_id` (from verified JWT) as part of the agent's
instructions or as a context variable injected at the FastAPI endpoint
level before invoking the agent.

**Rationale**: The MCP specification warns against token passthrough.
The verified `user_id` from the JWT is injected into the agent context
before the agent runs, ensuring MCP tools operate on the correct user's
data without receiving raw tokens.

**Alternatives considered**:
- MCP Context metadata: The `Context` parameter supports metadata, but
  passing user_id via agent instructions is simpler and equally secure
  since the agent only runs within a single request scope.
- Token passthrough to MCP tools: Explicitly rejected per MCP security
  best practices.

## R4: OpenAI ChatKit Frontend Integration

**Decision**: Use `@openai/chatkit-react` npm package with a custom
backend configuration pointing to our FastAPI chat endpoint.

**Rationale**: ChatKit provides a complete chat UI out of the box with
streaming support, tool call rendering, and a clean component API.
The custom backend (`CustomApiConfig`) approach allows ChatKit to
communicate with our FastAPI server rather than OpenAI's API directly.

**Alternatives considered**:
- Custom React chat UI: Rejected because ChatKit provides all needed
  functionality (message rendering, loading states, tool call display)
  with significantly less development effort.
- OpenAI-hosted workflow sessions: Rejected because our backend owns
  the conversation state and agent orchestration; we need full control
  over the request cycle.

**Key patterns**:
```jsx
// Install: npm install @openai/chatkit-react
// Add script: <script src="https://cdn.platform.openai.com/deployments/chatkit/chatkit.js" async />
import { ChatKit } from '@openai/chatkit-react';

// Configure custom backend
chatkit.setOptions({
  api: {
    url: 'https://your-backend.com/api/{user_id}/chat',
    // Custom headers for JWT
  }
});
```

## R5: Conversation History Reconstruction

**Decision**: On each request, query all messages for the given
`conversation_id` ordered by `created_at`, format them as the Agents
SDK input list, and pass to `Runner.run()`.

**Rationale**: This ensures the backend remains fully stateless.
Performance is acceptable for conversations up to 100+ messages since
we query by indexed `conversation_id` foreign key.

**Alternatives considered**:
- Cache recent messages in Redis: Rejected for initial implementation
  to maintain simplicity. Can be added as optimization later.
- Store pre-formatted agent input: Rejected because it couples the
  storage format to the SDK version.

## R6: Database Models for Conversations

**Decision**: Add `Conversation` and `Message` SQLModel tables with
UUID primary keys (consistent with existing `User` and `Task` models),
foreign keys to `users`, and proper indexes.

**Rationale**: Follows the existing codebase patterns (UUID PKs,
`created_at`/`updated_at` timestamps, SQLModel with relationships).
The `Message` table includes a `role` enum field for `user`/`assistant`.

**Alternatives considered**:
- Single `messages` table without `conversations`: Rejected because
  conversations need metadata (created_at, updated_at for ordering)
  and grouping semantics.
- Integer auto-increment PKs: Rejected to stay consistent with existing
  UUID pattern in the codebase.
