import json
from typing import List

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from database import Base, engine, get_db
import models
import schemas
from agent import run_agent, generate_title
from tools import TOOL_META, TOOL_SCHEMAS
from config import CORS_ORIGINS

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Tool Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/tools")
def list_tools():
    return [
        {"name": s["name"], "description": s["description"], **TOOL_META.get(s["name"], {})}
        for s in TOOL_SCHEMAS
    ]


@app.post("/api/conversations", response_model=schemas.ConversationOut)
def create_conversation(db: Session = Depends(get_db)):
    conv = models.Conversation(title="New Chat")
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return conv


@app.get("/api/conversations", response_model=List[schemas.ConversationOut])
def list_conversations(db: Session = Depends(get_db)):
    return db.query(models.Conversation).order_by(models.Conversation.updated_at.desc()).all()


@app.get("/api/conversations/{conversation_id}")
def get_conversation(conversation_id: str, db: Session = Depends(get_db)):
    conv = db.query(models.Conversation).filter(models.Conversation.id == conversation_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    messages = (
        db.query(models.Message)
        .filter(models.Message.conversation_id == conversation_id)
        .order_by(models.Message.created_at.asc())
        .all()
    )
    tool_calls = (
        db.query(models.ToolCall)
        .filter(models.ToolCall.conversation_id == conversation_id)
        .order_by(models.ToolCall.created_at.asc())
        .all()
    )

    return {
        "conversation": schemas.ConversationOut.model_validate(conv),
        "messages": [schemas.MessageOut.model_validate(m) for m in messages],
        "tool_calls": [schemas.ToolCallOut.model_validate(t) for t in tool_calls],
    }


@app.delete("/api/conversations/{conversation_id}")
def delete_conversation(conversation_id: str, db: Session = Depends(get_db)):
    conv = db.query(models.Conversation).filter(models.Conversation.id == conversation_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    db.delete(conv)
    db.commit()
    return {"deleted": True}


@app.get("/api/conversations/{conversation_id}/messages", response_model=List[schemas.MessageOut])
def get_messages(conversation_id: str, db: Session = Depends(get_db)):
    return (
        db.query(models.Message)
        .filter(models.Message.conversation_id == conversation_id)
        .order_by(models.Message.created_at.asc())
        .all()
    )


@app.get("/api/conversations/{conversation_id}/tools", response_model=List[schemas.ToolCallOut])
def get_tool_calls(conversation_id: str, db: Session = Depends(get_db)):
    return (
        db.query(models.ToolCall)
        .filter(models.ToolCall.conversation_id == conversation_id)
        .order_by(models.ToolCall.created_at.asc())
        .all()
    )


@app.post("/api/chat", response_model=schemas.ChatResponse)
def chat(req: schemas.ChatRequest, db: Session = Depends(get_db)):
    if not req.message or not req.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    is_new = False
    if req.conversation_id:
        conv = db.query(models.Conversation).filter(models.Conversation.id == req.conversation_id).first()
        if not conv:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        conv = models.Conversation(title="New Chat")
        db.add(conv)
        db.commit()
        db.refresh(conv)
        is_new = True

    user_msg = models.Message(conversation_id=conv.id, role="user", content=req.message)
    db.add(user_msg)
    db.commit()
    db.refresh(user_msg)

    prior_messages = (
        db.query(models.Message)
        .filter(models.Message.conversation_id == conv.id)
        .order_by(models.Message.created_at.asc())
        .all()
    )
    history = [{"role": m.role, "content": m.content} for m in prior_messages]

    saved_tool_calls = []

    def on_tool_result(tool_name, arguments, result, status, execution_time):
        tc = models.ToolCall(
            conversation_id=conv.id,
            message_id=user_msg.id,
            tool_name=tool_name,
            arguments=json.dumps(arguments),
            result=json.dumps(result),
            status=status,
            execution_time=execution_time,
        )
        db.add(tc)
        db.commit()
        db.refresh(tc)
        saved_tool_calls.append(tc)

    try:
        agent_result = run_agent(history, on_tool_result=on_tool_result)
        final_text = agent_result["final_text"]
    except Exception as exc:  # noqa: BLE001
        final_text = f"Sorry, something went wrong while processing your request: {exc}"

    assistant_msg = models.Message(conversation_id=conv.id, role="assistant", content=final_text)
    db.add(assistant_msg)

    if is_new:
        conv.title = generate_title(req.message)

    db.commit()
    db.refresh(assistant_msg)
    db.refresh(conv)

    return {
        "conversation_id": conv.id,
        "title": conv.title,
        "user_message": schemas.MessageOut.model_validate(user_msg),
        "assistant_message": schemas.MessageOut.model_validate(assistant_msg),
        "tool_calls": [schemas.ToolCallOut.model_validate(t) for t in saved_tool_calls],
    }
