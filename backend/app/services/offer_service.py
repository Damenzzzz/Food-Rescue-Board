from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Offer, Reservation, User
from app.schemas.offer import OfferCreate, OfferUpdate


def list_offers(db: Session, available: bool = False, q: str | None = None, baker_id: int | None = None):
    stmt = select(Offer).order_by(Offer.pickup_deadline)
    if available:
        stmt = stmt.where(Offer.available_portions > 0, Offer.pickup_deadline > func.now())
    if q:
        stmt = stmt.where(Offer.title.ilike(f"%{q.strip()}%"))
    if baker_id:
        stmt = stmt.where(Offer.baker_id == baker_id)
    return db.scalars(stmt).all()


def get_offer(db: Session, offer_id: int, lock: bool = False) -> Offer:
    stmt = select(Offer).where(Offer.id == offer_id)
    if lock:
        stmt = stmt.with_for_update(of=Offer)
    offer = db.scalar(stmt)
    if offer is None:
        raise HTTPException(404, "Item not found")
    return offer


def check_can_edit(user: User, offer: Offer):
    if user.role == "owner":
        return
    if user.role == "baker" and offer.baker_id == user.id:
        return
    raise HTTPException(403, "You can only modify your own items")


def create_offer(db: Session, data: OfferCreate, user: User) -> Offer:
    offer = Offer(**data.model_dump(), baker_id=user.id, available_portions=data.total_portions)
    db.add(offer)
    db.commit()
    return get_offer(db, offer.id)


def update_offer(db: Session, offer_id: int, data: OfferUpdate, user: User) -> Offer:
    offer = get_offer(db, offer_id, lock=True)
    check_can_edit(user, offer)
    changes = data.model_dump(exclude_unset=True, exclude_none=True)

    if "total_portions" in changes:
        reserved = offer.total_portions - offer.available_portions
        if changes["total_portions"] < reserved:
            raise HTTPException(409, f"{reserved} portions are already reserved, total cannot be lower")
        offer.available_portions = changes["total_portions"] - reserved

    for field, value in changes.items():
        setattr(offer, field, value)

    if offer.discount_price >= offer.original_price:
        raise HTTPException(422, "Discount price must be lower than the original price")

    db.commit()
    return get_offer(db, offer.id)


def delete_offer(db: Session, offer_id: int, user: User):
    offer = get_offer(db, offer_id, lock=True)
    check_can_edit(user, offer)
    used = db.scalar(
        select(func.count())
        .select_from(Reservation)
        .where(Reservation.offer_id == offer.id, Reservation.status != "cancelled")
    )
    if used:
        raise HTTPException(409, "Item has active or collected reservations and cannot be deleted")
    db.delete(offer)
    db.commit()
