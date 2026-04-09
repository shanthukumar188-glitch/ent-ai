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


# 🔹 REGISTER
@router.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):

    # 🔒 Password validation
    if not validate_password(user.password):
        return {
            "error": "Password must be 8+ chars, include 1 capital letter and 1 number"
        }

    # 🔥 ONLY ONE ADMIN CHECK
    if user.role == "Admin":
        existing_admin = db.query(User).filter(User.role == "Admin").first()
        if existing_admin:
            return {"error": "Admin already exists"}

    # 🔐 Hash password
    hashed_password = hashlib.sha256(user.password.encode()).hexdigest()

    # 👤 Create user
    new_user = User(
        username=user.username,
        email=None,
        password_hash=hashed_password,  # ✅ correct column
        role=user.role,
        is_active=True
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "User registered successfully",
        "user_id": str(new_user.id)
    }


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