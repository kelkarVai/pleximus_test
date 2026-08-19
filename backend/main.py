import json
from datetime import datetime
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Conversation, Message, ToolCall
from schemas import (
    ConversationCreate, ConversationOut, MessageOut, ToolCallOut,
    ChatRequest, ChatResponse, ToolActivity
)
from agent import run_agent

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Tool Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def generate_title(first_message: str) -> str:
    text = (first_message or "").strip()
    if not text:
        return "New Chat"
    words = text.split()
    return " ".join(words[:4]).strip().title()

@app.post("/api/conversations", response_model=ConversationOut)
def create_conversation(payload: ConversationCreate, db: Session = Depends(get_db)):
    conv = Conversation(title=payload.title or "New Chat")
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return conv

@app.get("/api/conversations", response_model=list[ConversationOut])
def list_conversations(db: Session = Depends(get_db)):
    return db.query(Conversation).order_by(Conversation.updated_at.desc()).all()

@app.get("/api/conversations/{conversation_id}", response_model=ConversationOut)
def get_conversation(conversation_id: int, db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conv

@app.delete("/api/conversations/{conversation_id}")
def delete_conversation(conversation_id: int, db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter(Conversation.id == conversation_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    db.delete(conv)
    db.commit()
    return {"ok": True}

@app.get("/api/conversations/{conversation_id}/messages", response_model=list[MessageOut])
def get_messages(conversation_id: int, db: Session = Depends(get_db)):
    return db.query(Message).filter(Message.conversation_id == conversation_id).order_by(Message.created_at.asc()).all()

@app.get("/api/conversations/{conversation_id}/tools", response_model=list[ToolCallOut])
def get_tools(conversation_id: int, db: Session = Depends(get_db)):
    return db.query(ToolCall).filter(ToolCall.conversation_id == conversation_id).order_by(ToolCall.created_at.asc()).all()

@app.delete("/api/conversations")
def delete_all_conversations(db: Session = Depends(get_db)):
    db.query(ToolCall).delete()
    db.query(Message).delete()
    db.query(Conversation).delete()
    db.commit()
    return {"ok": True}


@app.post("/api/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, db: Session = Depends(get_db)):
    conv = db.query(Conversation).filter(Conversation.id == payload.conversation_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    user_msg = Message(conversation_id=conv.id, role="user", content=payload.message)
    db.add(user_msg)
    db.commit()
    db.refresh(user_msg)

    existing_messages = db.query(Message).filter(Message.conversation_id == conv.id).order_by(Message.created_at.asc()).all()
    prior = [{"role": m.role, "content": m.content} for m in existing_messages if m.role in ("user", "assistant")][:-1]

    try:
        assistant_text, tool_acts = run_agent(payload.message, prior)
    except Exception as e:
        assistant_text = f"I couldn't reach the LLM right now. Error: {str(e)}"
        tool_acts = []

    for t in tool_acts:
        tool_msg = Message(
            conversation_id=conv.id,
            role="tool",
            content=f"{t['tool_name']} -> {json.dumps(t['result'])}"
        )
        db.add(tool_msg)
        db.commit()
        db.refresh(tool_msg)

        db_tool = ToolCall(
            conversation_id=conv.id,
            message_id=tool_msg.id,
            tool_name=t["tool_name"],
            arguments=json.dumps(t["arguments"]),
            result=json.dumps(t["result"]),
            status=t["status"],
            execution_time=t["execution_time"],
        )
        db.add(db_tool)
        db.commit()

    assistant_msg = Message(conversation_id=conv.id, role="assistant", content=assistant_text)
    db.add(assistant_msg)

    if conv.title == "New Chat":
        conv.title = generate_title(payload.message)

    conv.updated_at = datetime.utcnow()
    db.commit()

    return ChatResponse(
        assistant_message=assistant_text,
        tool_activities=[ToolActivity(**t) for t in tool_acts]
    )