from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.database import SessionLocal
from backend.models import User, Message, Conversation
from backend.agent.agent_service import AgentService
from backend.schemas import AskRequest
import uuid

router = APIRouter()
agent = AgentService()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/ask")
def ask(req: AskRequest, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.id == req.user_id).first()

    if not user:
        return {"error": "User not found"}

    # 🔥 Get or create conversation
    conversation = db.query(Conversation)\
        .filter(Conversation.user_id == req.user_id)\
        .first()

    if not conversation:
        conversation = Conversation(
            id=uuid.uuid4(),
            user_id=req.user_id,
            title="New Chat"
        )
        db.add(conversation)
        db.commit()

    # 🔥 Get last sequence_no
    last_msg = db.query(Message)\
        .filter(Message.conversation_id == conversation.id)\
        .order_by(Message.sequence_no.desc())\
        .first()

    next_seq = 1 if not last_msg else last_msg.sequence_no + 1

    # 🔥 MEMORY (last 3 messages)
    history = db.query(Message)\
        .filter(Message.conversation_id == conversation.id)\
        .order_by(Message.sequence_no.desc())\
        .limit(3).all()

    context = " ".join([h.question + " " + h.answer for h in history])

    # 🔥 AI CALL
    answer = agent.ask(req.query, user.role)

    # 🔥 STORE MESSAGE
    msg = Message(
        id=uuid.uuid4(),
        conversation_id=conversation.id,
        sequence_no=next_seq,
        question=req.query,
        answer=answer
    )

    db.add(msg)
    db.commit()

    return {
        "answer": answer,
        "conversation_id": str(conversation.id)
    }