from pydantic import BaseModel
from uuid import UUID


class UserCreate(BaseModel):
    username: str
    password: str
    role: str


class UserLogin(BaseModel):
    username: str
    password: str


class AskRequest(BaseModel):
    user_id: UUID
    query: str