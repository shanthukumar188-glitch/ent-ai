from sqlalchemy import Column, String, Text, ForeignKey, Integer, Boolean, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID
from backend.database import Base
import uuid


class User(Base):
    __tablename__ = "users"
    __table_args__ = {"schema": "app"}

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String)
    email = Column(String)
    password_hash = Column(Text)
    role = Column(String)
    is_active = Column(Boolean, default=True)


class Conversation(Base):
    __tablename__ = "conversations"
    __table_args__ = {"schema": "app"}

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("app.users.id"))
    title = Column(String)


class Message(Base):
    __tablename__ = "messages"
    __table_args__ = {"schema": "app"}

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id = Column(UUID(as_uuid=True), ForeignKey("app.conversations.id"))
    sequence_no = Column(Integer)
    question = Column(Text)
    answer = Column(Text)