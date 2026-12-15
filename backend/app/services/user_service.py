from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User


def list_users(db: Session):
    return db.scalars(select(User).order_by(User.role, User.full_name)).all()


def change_role(db: Session, user_id: int, role: str, current: User) -> User:
    if user_id == current.id:
        raise HTTPException(409, "You cannot change your own role")
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(404, "User not found")
    user.role = role
    db.commit()
    return user
