from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import require_roles
from app.models import User
from app.schemas.stats import StatsOut
from app.schemas.user import RoleUpdate, UserOut
from app.services import stats_service, user_service

router = APIRouter(prefix="/api", tags=["owner"])

owner = require_roles("owner")


@router.get("/stats", response_model=StatsOut)
def stats(user: User = Depends(owner), db: Session = Depends(get_db)):
    return stats_service.get_stats(db)


@router.get("/users", response_model=list[UserOut])
def users(user: User = Depends(owner), db: Session = Depends(get_db)):
    return user_service.list_users(db)


@router.patch("/users/{user_id}/role", response_model=UserOut)
def change_role(user_id: int, data: RoleUpdate, user: User = Depends(owner), db: Session = Depends(get_db)):
    return user_service.change_role(db, user_id, data.role, user)
