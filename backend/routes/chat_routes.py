from fastapi import APIRouter
from backend.database import SessionLocal
from backend.models import Conversation, Message

router = APIRouter()


@router.get("/conversations/{user_id}")
def get_conversations(user_id: str):
    db = SessionLocal()

    convs = db.query(Conversation)\
        .filter(Conversation.user_id == user_id)\
        .all()

    return [{"id": str(c.id)} for c in convs]


@router.get("/messages/{conversation_id}")
def get_messages(conversation_id: str):
    db = SessionLocal()

    msgs = db.query(Message)\
        .filter(Message.conversation_id == conversation_id)\
        .order_by(Message.sequence_no)\
        .all()

    return [
        {
            "question": m.question,
            "answer": m.answer
        }
        for m in msgs
    ]