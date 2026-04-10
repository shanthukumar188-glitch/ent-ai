from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.database import SessionLocal
from backend.models import User, Conversation, Message
from backend.agent.agent_service import AgentService
from pydantic import BaseModel
import uuid
from fastapi.responses import StreamingResponse
import time

router = APIRouter()
agent = AgentService()


class AskRequest(BaseModel):
    user_id: str
    query: str


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ✅ NORMAL RESPONSE
@router.post("/ask")
def ask(req: AskRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == req.user_id).first()

    conv = db.query(Conversation).filter(
        Conversation.user_id == req.user_id
    ).first()

    if not conv:
        conv = Conversation(
            id=str(uuid.uuid4()),
            user_id=req.user_id
        )
        db.add(conv)
        db.commit()

    history = db.query(Message).filter(
        Message.conversation_id == conv.id
    ).order_by(Message.sequence_no).all()

    answer = agent.ask(req.query, user.role, history)

    seq = len(history) + 1

    msg = Message(
        id=str(uuid.uuid4()),
        conversation_id=conv.id,
        sequence_no=seq,
        question=req.query,
        answer=answer
    )

    db.add(msg)
    db.commit()

    return {
        "answer": answer,
        "conversation_id": conv.id
    }


# ✅ STREAMING LIKE CHATGPT
@router.post("/ask-stream")
def ask_stream(req: AskRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == req.user_id).first()

    conv = db.query(Conversation).filter(
        Conversation.user_id == req.user_id
    ).first()

    history = db.query(Message).filter(
        Message.conversation_id == conv.id
    ).order_by(Message.sequence_no).all()

    full_answer = agent.ask(req.query, user.role, history)

    def stream():
        for word in full_answer.split():
            yield word + " "
            time.sleep(0.03)

    return StreamingResponse(stream(), media_type="text/plain")