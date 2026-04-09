from sqlalchemy.orm import Session
from backend.models import User

def authenticate(db: Session, username, password):
    return db.query(User).filter(
        User.username == username,
        User.password == password
    ).first()