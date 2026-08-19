from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import datetime

class ConversationCreate(BaseModel):
    title: Optional[str] = "New Chat"

class ConversationOut(BaseModel):
    id: int
    title: str
    created_at: datetime
    updated_at: datetime
    class Config:
        from_attributes = True

class MessageOut(BaseModel):
    id: int
    conversation_id: int
    role: str
    content: str
    created_at: datetime
    class Config:
        from_attributes = True

class ToolCallOut(BaseModel):
    id: int
    conversation_id: int
    message_id: Optional[int]
    tool_name: str
    arguments: str
    result: str
    status: str
    execution_time: float
    created_at: datetime
    class Config:
        from_attributes = True

class ChatRequest(BaseModel):
    conversation_id: int
    message: str

class ToolActivity(BaseModel):
    tool_name: str
    arguments: Any
    result: Any
    status: str
    execution_time: float

class ChatResponse(BaseModel):
    assistant_message: str
    tool_activities: List[ToolActivity]