from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import require_roles
from app.models import User
from app.schemas.reservation import ReservationCreate, ReservationOut, Status
from app.services import reservation_service

router = APIRouter(prefix="/api", tags=["reservations"])

customer = require_roles("customer")
cashier = require_roles("owner", "cashier")


@router.post("/offers/{offer_id}/reservations", response_model=ReservationOut, status_code=201)
def create_reservation(
    offer_id: int,
    data: ReservationCreate,
    user: User = Depends(customer),
    db: Session = Depends(get_db),
):
    return reservation_service.create_reservation(db, offer_id, data.quantity, user)


@router.get("/reservations/me", response_model=list[ReservationOut])
def my_reservations(user: User = Depends(customer), db: Session = Depends(get_db)):
    return reservation_service.list_my(db, user)


@router.post("/reservations/{reservation_id}/cancel", response_model=ReservationOut)
def cancel_reservation(reservation_id: int, user: User = Depends(customer), db: Session = Depends(get_db)):
    return reservation_service.cancel_reservation(db, reservation_id, user)


@router.get("/reservations", response_model=list[ReservationOut])
def all_reservations(
    status: Status | None = None,
    code: str | None = Query(default=None, max_length=6),
    user: User = Depends(cashier),
    db: Session = Depends(get_db),
):
    return reservation_service.list_all(db, status=status, code=code)


@router.post("/reservations/{reservation_id}/collect", response_model=ReservationOut)
def collect_reservation(reservation_id: int, user: User = Depends(cashier), db: Session = Depends(get_db)):
    return reservation_service.collect_reservation(db, reservation_id)
