from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlmodel import Session
from typing import List
from uuid import UUID
from ..database import get_session
from ..middleware.auth import get_current_user
from ..models.user import User
from ..services.chat_service import ChatService
from ..services.agent_service import AgentService
from ..schemas.chat import ChatRequest, ChatResponse, ToolCall
from ..schemas.conversation import ConversationSummary, MessageRead
from ..config import settings
from ..rate_limiter import limiter

router = APIRouter(prefix="", tags=["chat", "conversations"])


@router.post("/api/{user_id}/chat", response_model=ChatResponse)
@limiter.limit(settings.rate_limit_chat)
async def send_chat_message(
    request: Request,
    user_id: UUID,
    chat_request: ChatRequest,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Send a chat message and get an AI-powered response.

    This endpoint handles the complete chat flow:
    1. Verifies the user is authorized to chat as this user_id
    2. Creates or retrieves the conversation
    3. Stores the user's message
    4. Calls the AI agent with conversation history
    5. Stores and returns the assistant's response

    The AI agent has access to todo management tools and can perform
    operations like creating, listing, updating, and deleting tasks.
    """
    # Security check: Verify user_id matches authenticated user
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only send messages as yourself"
        )

    # Validate message is not empty (Pydantic handles min_length=1, but add explicit check)
    if not chat_request.message.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message cannot be empty"
        )

    chat_service = ChatService(session)

    try:
        # Step 1: Get or create conversation
        if chat_request.conversation_id:
            # Verify conversation exists and belongs to user
            conversation = chat_service.get_conversation(
                chat_request.conversation_id,
                user_id
            )
            if not conversation:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Conversation not found"
                )
            conversation_id = chat_request.conversation_id
        else:
            # Create new conversation
            conversation = chat_service.create_conversation(user_id)
            conversation_id = conversation.id

        # Step 2: Store user message BEFORE calling agent
        # This ensures the message is persisted even if the agent call fails
        try:
            chat_service.add_message(
                conversation_id,
                user_id,
                "user",
                chat_request.message
            )
        except ValueError as e:
            # This shouldn't happen since we verified conversation exists above
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(e)
            )

        # Step 3: Update conversation timestamp after user message
        chat_service.update_conversation_timestamp(conversation_id)

        # Step 4: Fetch all messages for conversation history
        messages = chat_service.get_messages(conversation_id, user_id)

        # Step 5: Format messages for agent (OpenAI format)
        formatted_messages = [
            {"role": msg.role, "content": msg.content}
            for msg in messages
        ]

        # Step 6: Call AI agent (async operation)
        # AgentService.run_agent already raises HTTPException 503 on failure
        agent_result = await AgentService.run_agent(
            formatted_messages,
            str(user_id)
        )

        # Step 7: Store assistant response
        assistant_message = chat_service.add_message(
            conversation_id,
            user_id,
            "assistant",
            agent_result["response"]
        )

        # Step 8: Update conversation timestamp after assistant response
        chat_service.update_conversation_timestamp(conversation_id)

        # Step 9: Format and return response
        tool_calls = [
            ToolCall(
                tool_name=tc["tool_name"],
                input=tc["input"],
                output=tc["output"]
            )
            for tc in agent_result["tool_calls"]
        ]

        return ChatResponse(
            conversation_id=conversation_id,
            response=agent_result["response"],
            tool_calls=tool_calls
        )

    except HTTPException:
        # Re-raise HTTP exceptions (from agent service or validation)
        raise
    except ValueError as e:
        # Handle ValueError from chat_service methods
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        # Catch-all for unexpected errors
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process chat message: {str(e)}"
        )


@router.get("/api/{user_id}/conversations", response_model=List[ConversationSummary])
def list_conversations(
    user_id: UUID,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    List all conversations for the authenticated user.

    Returns conversations ordered by most recently updated first.
    Each conversation includes its ID and timestamps.
    """
    # Security check: Verify user_id matches authenticated user
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own conversations"
        )

    chat_service = ChatService(session)

    try:
        conversations = chat_service.list_conversations(user_id)

        # Convert to response schema
        return [
            ConversationSummary(
                id=conv.id,
                created_at=conv.created_at,
                updated_at=conv.updated_at
            )
            for conv in conversations
        ]

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve conversations: {str(e)}"
        )


@router.get(
    "/api/{user_id}/conversations/{conversation_id}/messages",
    response_model=List[MessageRead]
)
def get_conversation_messages(
    user_id: UUID,
    conversation_id: UUID,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get all messages in a specific conversation.

    Returns messages ordered by creation time (oldest first).
    Each message includes the role (user/assistant), content, and timestamp.
    """
    # Security check: Verify user_id matches authenticated user
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own conversations"
        )

    chat_service = ChatService(session)

    try:
        # Verify conversation exists and belongs to user
        conversation = chat_service.get_conversation(conversation_id, user_id)
        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found"
            )

        # Get all messages
        messages = chat_service.get_messages(conversation_id, user_id)

        # Convert to response schema
        return [
            MessageRead(
                id=msg.id,
                role=msg.role,
                content=msg.content,
                created_at=msg.created_at
            )
            for msg in messages
        ]

    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except ValueError as e:
        # Handle ValueError from chat_service.get_messages
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve messages: {str(e)}"
        )
