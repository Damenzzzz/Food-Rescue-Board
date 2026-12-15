from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User
from app.schemas.user import LoginIn, RegisterIn
from app.security import create_token, hash_password, verify_password


def register(db: Session, data: RegisterIn) -> User:
    email = data.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "A user with this email already exists")
    user = User(
        email=email,
        full_name=data.full_name.strip(),
        password_hash=hash_password(data.password),
        role="customer",
    )
    db.add(user)
    db.commit()
    return user


def login(db: Session, data: LoginIn) -> str:
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Invalid email or password")
    return create_token(user.id)
