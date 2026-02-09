from pydantic import BaseModel, Field
from typing import Optional, List, Any
from uuid import UUID


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    conversation_id: Optional[UUID] = None


class ToolCall(BaseModel):
    tool_name: str
    input: dict[str, Any]
    output: str


class ChatResponse(BaseModel):
    conversation_id: UUID
    response: str
    tool_calls: List[ToolCall]
