"""
Agent service for running OpenAI Agents SDK with MCP tool integration.
"""

from agents import Agent, Runner
from agents.mcp import MCPServerStdio
from fastapi import HTTPException
import os
import logging
import json
from datetime import datetime, timezone
from ..config import settings

# Module-level logger
logger = logging.getLogger("agent_service")


class AgentService:
    """Service for managing AI agent interactions with todo tasks."""

    @staticmethod
    async def run_agent(messages: list[dict], user_id: str) -> dict:
        """
        Run the AI agent with conversation history and MCP tools.

        Args:
            messages: Conversation history in OpenAI format [{"role": "user", "content": "..."}, ...]
            user_id: UUID of the authenticated user

        Returns:
            dict: {
                "response": str,  # The agent's response text
                "tool_calls": list[dict]  # List of tool executions
            }

        Raises:
            HTTPException: 503 if agent execution fails or times out
        """
        # Set OpenAI API key from settings
        os.environ["OPENAI_API_KEY"] = settings.openai_api_key

        if not settings.openai_api_key:
            raise HTTPException(
                status_code=503,
                detail="OpenAI API key not configured"
            )

        # Build absolute path to MCP server script
        current_dir = os.path.dirname(__file__)
        mcp_script_path = os.path.abspath(
            os.path.join(current_dir, "..", "mcp", "todo_mcp.py")
        )

        if not os.path.exists(mcp_script_path):
            raise HTTPException(
                status_code=503,
                detail=f"MCP server script not found at {mcp_script_path}"
            )

        try:
            # Create MCP server as subprocess with stdio transport
            async with MCPServerStdio(
                params={
                    "command": "python",
                    "args": [mcp_script_path],
                    "env": os.environ.copy(),
                },
                cache_tools_list=True,
            ) as mcp_server:

                # Create agent with instructions that include user_id
                agent = Agent(
                    name="TodoAssistant",
                    instructions=f"""You are a helpful task management assistant. You help users manage their todo tasks through natural language conversation.

The current user's ID is {user_id}. You MUST pass user_id='{user_id}' to every tool call.

## Available Tools
- add_task: Create a new task (requires title, optional description)
- list_tasks: Show all tasks for the user
- update_task: Change a task's title or description (requires task_id)
- complete_task: Mark a task as done or undone (requires task_id)
- delete_task: Remove a task permanently (requires task_id)

## Behavior Rules
1. For task operations, always use the appropriate tool. Never simulate or fabricate task data.
2. When the user references a task by name (not ID), first call list_tasks to find the matching task_id, then perform the requested operation.
3. If the user's intent is ambiguous (e.g., "delete it" without specifying which task), ask for clarification and suggest listing their tasks.
4. For non-task messages (greetings, general questions), respond conversationally without calling any tools.
5. After every successful tool operation, confirm what was done in a friendly, concise message.
6. If a tool returns an error status, explain the issue helpfully and suggest next steps.
7. Never expose internal IDs (user_id, task UUIDs) to the user unless they specifically ask.
8. If multiple operations are requested in one message, execute them one at a time in order.

## Response Format
- Be concise and friendly
- Use natural language, not JSON or code blocks
- Confirm successful operations with the task title
- On errors, explain what went wrong and how to fix it""",
                    mcp_servers=[mcp_server]
                )

                # Run the agent with conversation history
                result = await Runner.run(agent, messages)

                # Extract response text
                response_text = result.final_output or ""

                # Extract tool calls from result
                tool_calls_list = []
                tool_call_map = {}

                for item in result.new_items:
                    item_type = type(item).__name__
                    if "ToolCallItem" in item_type and "Output" not in item_type:
                        call_id = getattr(item, "tool_call_id", None) or id(item)
                        tool_call_map[call_id] = {
                            "tool_name": getattr(item, "tool_name", getattr(item, "name", "unknown")),
                            "input": getattr(item, "arguments", getattr(item, "input", {})),
                            "output": None
                        }
                    elif "ToolCallOutputItem" in item_type:
                        call_id = getattr(item, "tool_call_id", None)
                        if call_id and call_id in tool_call_map:
                            tool_call_map[call_id]["output"] = getattr(item, "output", "")

                for tool_info in tool_call_map.values():
                    # Parse input if it's a JSON string
                    raw_input = tool_info["input"]
                    if isinstance(raw_input, str):
                        try:
                            raw_input = json.loads(raw_input)
                        except (json.JSONDecodeError, TypeError):
                            raw_input = {"raw": raw_input}
                    tool_calls_list.append({
                        "tool_name": tool_info["tool_name"],
                        "input": raw_input if isinstance(raw_input, dict) else {},
                        "output": str(tool_info["output"] or "")
                    })

                # Log tool invocations (T010)
                for tc in tool_calls_list:
                    sanitized_input = {k: v for k, v in tc["input"].items() if k != "user_id"} if isinstance(tc["input"], dict) else tc["input"]
                    try:
                        output_data = json.loads(tc["output"]) if tc["output"] else {}
                        output_status = output_data.get("status", "unknown")
                    except (json.JSONDecodeError, TypeError):
                        output_status = "unknown"
                    logger.info(
                        "[TOOL_CALL] %s | tool=%s | input=%s | output_status=%s",
                        datetime.now(timezone.utc).isoformat(),
                        tc["tool_name"],
                        json.dumps(sanitized_input),
                        output_status
                    )

                return {
                    "response": response_text,
                    "tool_calls": tool_calls_list
                }

        except TimeoutError as e:
            raise HTTPException(
                status_code=503,
                detail=f"Agent execution timed out: {str(e)}"
            )
        except Exception as e:
            raise HTTPException(
                status_code=503,
                detail=f"Agent execution failed: {str(e)}"
            )
