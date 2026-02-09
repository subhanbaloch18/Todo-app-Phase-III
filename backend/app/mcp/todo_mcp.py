"""
MCP server for Todo task management.
This server runs as a subprocess using stdio transport.
"""

from mcp.server.fastmcp import FastMCP
from uuid import UUID
from typing import Optional
import sys
import os
import json

# Add parent directory to path to enable imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from app.database import engine
from app.services.task_service import TaskService
from app.models.task import TaskCreate, TaskUpdate
from sqlmodel import Session

mcp_server = FastMCP("TodoMCP")


def create_db_session() -> Session:
    """Create a new database session for MCP tool execution."""
    return Session(engine)


def success_response(message: str, data: dict = None) -> str:
    """
    Create a standardized success response in JSON format.

    Args:
        message: Success message to return
        data: Optional dictionary containing response data

    Returns:
        JSON string with status, message, and data fields
    """
    return json.dumps({"status": "success", "message": message, "data": data or {}})


def error_response(message: str) -> str:
    """
    Create a standardized error response in JSON format.

    Args:
        message: Error message to return

    Returns:
        JSON string with status and message fields
    """
    return json.dumps({"status": "error", "message": message})


@mcp_server.tool()
def add_task(title: str, description: str = "", user_id: str = "") -> str:
    """
    Add a new task for the user. Returns structured JSON response.

    Args:
        title: The title of the task
        description: Optional description of the task
        user_id: The UUID of the user (required)

    Returns:
        JSON response with success status and task details or error message
    """
    try:
        if not user_id:
            return error_response("user_id is required")

        # Validate title
        title_stripped = title.strip()
        if not title_stripped:
            return error_response("Title cannot be empty")
        if len(title_stripped) > 200:
            return error_response("Title must be 200 characters or less")

        # Validate description
        if description and len(description) > 2000:
            return error_response("Description must be 2000 characters or less")

        user_uuid = UUID(user_id)

        with create_db_session() as session:
            task_service = TaskService(session)
            task_create = TaskCreate(title=title_stripped, description=description)
            task = task_service.create_task(task_create, user_uuid)

            return success_response(
                f"Task created successfully: '{task.title}'",
                {
                    "task_id": str(task.id),
                    "title": task.title,
                    "description": task.description or ""
                }
            )

    except ValueError as e:
        return error_response(f"Invalid user_id format - {str(e)}")
    except Exception as e:
        return error_response(f"Error creating task: {str(e)}")


@mcp_server.tool()
def list_tasks(user_id: str = "") -> str:
    """
    List all tasks for the user. Returns structured JSON response.

    Args:
        user_id: The UUID of the user (required)

    Returns:
        JSON response with task list or error message
    """
    try:
        if not user_id:
            return error_response("user_id is required")

        user_uuid = UUID(user_id)

        with create_db_session() as session:
            task_service = TaskService(session)
            tasks = task_service.get_tasks_by_user(user_uuid)

            if not tasks:
                return success_response(
                    "You have no tasks yet. Try adding one!",
                    {"tasks": [], "count": 0}
                )

            task_list = [
                {
                    "task_id": str(t.id),
                    "title": t.title,
                    "description": t.description or "",
                    "completed": t.completed
                }
                for t in tasks
            ]

            return success_response(
                f"Found {len(tasks)} task(s)",
                {"tasks": task_list, "count": len(tasks)}
            )

    except ValueError as e:
        return error_response(f"Invalid user_id format - {str(e)}")
    except Exception as e:
        return error_response(f"Error listing tasks: {str(e)}")


@mcp_server.tool()
def update_task(task_id: str, title: str = "", description: str = "", user_id: str = "") -> str:
    """
    Update an existing task. Returns structured JSON response.

    Args:
        task_id: The UUID of the task to update
        title: New title for the task (optional)
        description: New description for the task (optional)
        user_id: The UUID of the user (required)

    Returns:
        JSON response with success status and updated task details or error message
    """
    try:
        if not user_id:
            return error_response("user_id is required")

        if not task_id:
            return error_response("task_id is required")

        user_uuid = UUID(user_id)
        task_uuid = UUID(task_id)

        # Build update dict only with provided fields
        update_data = {}

        if title:
            title_stripped = title.strip()
            if not title_stripped:
                return error_response("Title cannot be empty")
            if len(title_stripped) > 200:
                return error_response("Title must be 200 characters or less")
            update_data['title'] = title_stripped

        if description:
            if len(description) > 2000:
                return error_response("Description must be 2000 characters or less")
            update_data['description'] = description

        if not update_data:
            return error_response("At least one field (title or description) must be provided for update")

        with create_db_session() as session:
            task_service = TaskService(session)
            task_update = TaskUpdate(**update_data)
            task = task_service.update_task(task_uuid, task_update, user_uuid)

            if not task:
                return error_response(f"Task {task_id} not found or you don't have permission to update it")

            return success_response(
                f"Task updated successfully: '{task.title}'",
                {
                    "task_id": str(task.id),
                    "title": task.title,
                    "description": task.description or ""
                }
            )

    except ValueError as e:
        return error_response(f"Invalid UUID format - {str(e)}")
    except Exception as e:
        return error_response(f"Error updating task: {str(e)}")


@mcp_server.tool()
def complete_task(task_id: str, user_id: str = "") -> str:
    """
    Toggle the completion status of a task. Returns structured JSON response.

    Args:
        task_id: The UUID of the task to toggle
        user_id: The UUID of the user (required)

    Returns:
        JSON response with success status and task completion state or error message
    """
    try:
        if not user_id:
            return error_response("user_id is required")

        if not task_id:
            return error_response("task_id is required")

        user_uuid = UUID(user_id)
        task_uuid = UUID(task_id)

        with create_db_session() as session:
            task_service = TaskService(session)
            task = task_service.toggle_task_completion(task_uuid, user_uuid)

            if not task:
                return error_response(f"Task {task_id} not found or you don't have permission to modify it")

            status_text = "completed" if task.completed else "incomplete"
            return success_response(
                f"Task '{task.title}' marked as {status_text}",
                {
                    "task_id": str(task.id),
                    "title": task.title,
                    "completed": task.completed
                }
            )

    except ValueError as e:
        return error_response(f"Invalid UUID format - {str(e)}")
    except Exception as e:
        return error_response(f"Error toggling task completion: {str(e)}")


@mcp_server.tool()
def delete_task(task_id: str, user_id: str = "") -> str:
    """
    Delete a task. Returns structured JSON response.

    Args:
        task_id: The UUID of the task to delete
        user_id: The UUID of the user (required)

    Returns:
        JSON response with success status or error message
    """
    try:
        if not user_id:
            return error_response("user_id is required")

        if not task_id:
            return error_response("task_id is required")

        user_uuid = UUID(user_id)
        task_uuid = UUID(task_id)

        with create_db_session() as session:
            task_service = TaskService(session)
            # Get task first to show its title in the success message
            task = task_service.get_task_by_id(task_uuid, user_uuid)

            if not task:
                return error_response(f"Task {task_id} not found or you don't have permission to delete it")

            task_title = task.title
            success = task_service.delete_task(task_uuid, user_uuid)

            if success:
                return success_response(
                    f"Task '{task_title}' deleted successfully",
                    {
                        "task_id": str(task_id),
                        "title": task_title
                    }
                )
            else:
                return error_response("Failed to delete task")

    except ValueError as e:
        return error_response(f"Invalid UUID format - {str(e)}")
    except Exception as e:
        return error_response(f"Error deleting task: {str(e)}")


if __name__ == "__main__":
    mcp_server.run()
