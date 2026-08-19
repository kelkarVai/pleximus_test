from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel


class ConversationOut(BaseModel):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MessageOut(BaseModel):
    id: str
    conversation_id: str
    role: str
    content: str
    created_at: datetime

    class Config:
        from_attributes = True


class ToolCallOut(BaseModel):
    id: str
    conversation_id: str
    message_id: Optional[str] = None
    tool_name: str
    arguments: str
    result: str
    status: str
    execution_time: float
    created_at: datetime

    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    conversation_id: Optional[str] = None
    message: str


class ChatResponse(BaseModel):
    conversation_id: str
    title: str
    user_message: MessageOut
    assistant_message: MessageOut
    tool_calls: List[ToolCallOut]
