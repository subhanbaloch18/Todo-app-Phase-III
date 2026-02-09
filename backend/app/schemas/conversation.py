from pydantic import BaseModel
from uuid import UUID
from datetime import datetime


class ConversationSummary(BaseModel):
    id: UUID
    created_at: datetime
    updated_at: datetime


class MessageRead(BaseModel):
    id: UUID
    role: str
    content: str
    created_at: datetime
