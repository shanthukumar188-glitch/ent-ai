from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.database import SessionLocal
from backend.models import User
from backend.schemas import UserCreate, UserLogin
from backend.utils.security import validate_password
import hashlib

router = APIRouter()


# 🔹 DB Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


from backend.utils.hashing import hash_password

@router.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):

    # 🔥 ONLY ONE ADMIN
    if user.role == "admin":
        existing_admin = db.query(User).filter(User.role == "admin").first()
        if existing_admin:
            return {"error": "Admin already exists"}

    # 🔥 HASH PASSWORD HERE
    hashed_pw = hash_password(user.password)

    new_user = User(
        username=user.username,
        password=hashed_pw,
        role=user.role
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"message": "User created"}
# 🔹 LOGIN
@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):

    # 🔐 Hash input password
    hashed_password = hashlib.sha256(user.password.encode()).hexdigest()

    db_user = db.query(User).filter(
        User.username == user.username,
        User.password_hash == hashed_password
    ).first()

    if not db_user:
        return {"error": "Invalid username or password"}

    return {
        "message": "Login successful",
        "user_id": str(db_user.id),
        "role": db_user.role
    }