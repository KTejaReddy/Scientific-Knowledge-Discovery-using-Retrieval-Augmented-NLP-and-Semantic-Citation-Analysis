"""RAG chat sessions + message endpoints (JSON and SSE streaming)."""
import asyncio
import json

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, rate_limited
from app.db.session import get_db
from app.models.user import User
from app.models.workspace import ChatMessage, ChatSession
from app.schemas import ChatCreateRequest, ChatRequest
from app.services.rag import run_rag

router = APIRouter(prefix="/chat", tags=["chat"])


@router.get("/sessions")
def list_sessions(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sessions = (
        db.query(ChatSession)
        .filter(ChatSession.user_id == user.id)
        .order_by(ChatSession.created_at.desc())
        .limit(40)
        .all()
    )
    out = []
    for s in sessions:
        msg_count = db.query(ChatMessage).filter(ChatMessage.session_id == s.id).count()
        out.append(
            {
                "id": s.id,
                "title": s.title,
                "model": s.model,
                "message_count": msg_count,
                "created_at": s.created_at.isoformat() if s.created_at else None,
            }
        )
    return {"items": out}


@router.post("/sessions")
def create_session(
    body: ChatCreateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session = ChatSession(user_id=user.id, title=body.title)
    db.add(session)
    db.commit()
    db.refresh(session)
    return {"id": session.id, "title": session.title}


@router.delete("/sessions/{session_id}")
def delete_session(
    session_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session = db.get(ChatSession, session_id)
    if session is None or session.user_id != user.id:
        raise HTTPException(status_code=404, detail="Session not found")
    db.query(ChatMessage).filter(ChatMessage.session_id == session_id).delete()
    db.delete(session)
    db.commit()
    return {"ok": True}


@router.get("/sessions/{session_id}/messages")
def session_messages(
    session_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session = db.get(ChatSession, session_id)
    if session is None or session.user_id != user.id:
        raise HTTPException(status_code=404, detail="Session not found")
    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at)
        .all()
    )
    return {
        "items": [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "citations": m.citations,
                "chunks": m.chunks,
                "confidence": m.confidence,
                "model": m.model,
                "latency_ms": m.latency_ms,
                "tokens": m.tokens,
                "created_at": m.created_at.isoformat() if m.created_at else None,
            }
            for m in messages
        ]
    }


@router.post("/send")
def send_message(
    body: ChatRequest,
    user: User = Depends(rate_limited("chat")),
    db: Session = Depends(get_db),
):
    return run_rag(db, user, body.session_id, body.message, body.model)


@router.post("/stream")
async def stream_message(
    body: ChatRequest,
    user: User = Depends(rate_limited("chat")),
    db: Session = Depends(get_db),
):
    """SSE stream: token-by-token answer, then a final JSON meta event."""
    result = run_rag(db, user, body.session_id, body.message, body.model)
    answer = result["answer"]
    meta = {k: v for k, v in result.items() if k != "answer"}

    async def event_stream():
        # Simulated streaming over the (already generated) answer.
        chunk = ""
        for char in answer:
            chunk += char
            if len(chunk) >= 24 or char in "\n ":
                yield f"data: {json.dumps({'type': 'token', 'text': chunk})}\n\n"
                chunk = ""
                await asyncio.sleep(0.005)
        if chunk:
            yield f"data: {json.dumps({'type': 'token', 'text': chunk})}\n\n"
        yield f"data: {json.dumps({'type': 'done', 'meta': meta})}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")
