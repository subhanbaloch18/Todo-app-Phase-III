from sqlmodel import Session, select
from typing import List, Optional
from uuid import UUID
from datetime import datetime
from ..models.conversation import Conversation
from ..models.message import Message


class ChatService:
    """Service for managing conversations and messages."""

    def __init__(self, session: Session):
        self.session = session

    def create_conversation(self, user_id: UUID) -> Conversation:
        """Create a new conversation for a specific user."""
        conversation = Conversation(user_id=user_id)
        self.session.add(conversation)
        self.session.commit()
        self.session.refresh(conversation)
        return conversation

    def get_conversation(self, conversation_id: UUID, user_id: UUID) -> Optional[Conversation]:
        """Get a specific conversation by ID for a specific user."""
        statement = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id
        )
        conversation = self.session.exec(statement).first()
        return conversation

    def list_conversations(self, user_id: UUID) -> List[Conversation]:
        """List all conversations for a specific user, ordered by most recently updated."""
        statement = (
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(Conversation.updated_at.desc())
        )
        conversations = self.session.exec(statement).all()
        return conversations

    def add_message(self, conversation_id: UUID, user_id: UUID, role: str, content: str) -> Message:
        """Add a new message to a conversation."""
        # Verify the conversation exists and belongs to the user
        conversation = self.get_conversation(conversation_id, user_id)
        if not conversation:
            raise ValueError(f"Conversation {conversation_id} not found or does not belong to user {user_id}")

        message = Message(
            conversation_id=conversation_id,
            user_id=user_id,
            role=role,
            content=content
        )
        self.session.add(message)
        self.session.commit()
        self.session.refresh(message)
        return message

    def get_messages(self, conversation_id: UUID, user_id: UUID) -> List[Message]:
        """Get all messages for a specific conversation, ordered by creation time."""
        # Verify the conversation exists and belongs to the user
        conversation = self.get_conversation(conversation_id, user_id)
        if not conversation:
            raise ValueError(f"Conversation {conversation_id} not found or does not belong to user {user_id}")

        statement = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.asc())
        )
        messages = self.session.exec(statement).all()
        return messages

    def update_conversation_timestamp(self, conversation_id: UUID) -> None:
        """Update the updated_at timestamp for a conversation."""
        statement = select(Conversation).where(Conversation.id == conversation_id)
        conversation = self.session.exec(statement).first()
        if conversation:
            conversation.updated_at = datetime.utcnow()
            self.session.add(conversation)
            self.session.commit()
