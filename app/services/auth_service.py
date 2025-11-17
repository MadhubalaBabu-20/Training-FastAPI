from app.models.user import User
from app.core.security import get_password_hash, verify_password, create_access_token
from sqlalchemy.orm import Session

def create_user(db: Session, username: str, password: str):
    hashed = get_password_hash(password)
    user = User(username=username, hashed_password=hashed)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def authenticate_user(db: Session, username: str, password: str):
    user = db.query(User).filter(User.username == username).first()
    if user and verify_password(password, user.hashed_password):
        return user
    return None
