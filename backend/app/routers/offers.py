from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import require_roles
from app.models import User
from app.schemas.offer import OfferCreate, OfferOut, OfferUpdate
from app.services import offer_service

router = APIRouter(prefix="/api/offers", tags=["offers"])

staff = require_roles("owner", "baker")


@router.get("", response_model=list[OfferOut])
def list_offers(
    available: bool = False,
    q: str | None = Query(default=None, max_length=100),
    db: Session = Depends(get_db),
):
    return offer_service.list_offers(db, available=available, q=q)


@router.get("/manage", response_model=list[OfferOut])
def manage_offers(user: User = Depends(staff), db: Session = Depends(get_db)):
    baker_id = None if user.role == "owner" else user.id
    return offer_service.list_offers(db, baker_id=baker_id)


@router.get("/{offer_id}", response_model=OfferOut)
def get_offer(offer_id: int, db: Session = Depends(get_db)):
    return offer_service.get_offer(db, offer_id)


@router.post("", response_model=OfferOut, status_code=201)
def create_offer(data: OfferCreate, user: User = Depends(staff), db: Session = Depends(get_db)):
    return offer_service.create_offer(db, data, user)


@router.patch("/{offer_id}", response_model=OfferOut)
def update_offer(offer_id: int, data: OfferUpdate, user: User = Depends(staff), db: Session = Depends(get_db)):
    return offer_service.update_offer(db, offer_id, data, user)


@router.delete("/{offer_id}", status_code=204)
def delete_offer(offer_id: int, user: User = Depends(staff), db: Session = Depends(get_db)):
    offer_service.delete_offer(db, offer_id, user)
