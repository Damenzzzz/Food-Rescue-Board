import secrets
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Reservation, User
from app.services.offer_service import get_offer

CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def make_code() -> str:
    return "".join(secrets.choice(CODE_ALPHABET) for _ in range(6))


def get_reservation(db: Session, reservation_id: int, lock: bool = False) -> Reservation:
    stmt = select(Reservation).where(Reservation.id == reservation_id)
    if lock:
        stmt = stmt.with_for_update(of=Reservation)
    reservation = db.scalar(stmt)
    if reservation is None:
        raise HTTPException(404, "Reservation not found")
    return reservation


def create_reservation(db: Session, offer_id: int, quantity: int, user: User) -> Reservation:
    offer = get_offer(db, offer_id, lock=True)

    if offer.pickup_deadline <= datetime.now(timezone.utc):
        raise HTTPException(409, "Pickup deadline has passed, reservation is not allowed")
    if quantity > offer.available_portions:
        raise HTTPException(409, f"Only {offer.available_portions} portions available")

    has_active = db.scalar(
        select(Reservation.id).where(
            Reservation.offer_id == offer.id,
            Reservation.user_id == user.id,
            Reservation.status == "active",
        )
    )
    if has_active:
        raise HTTPException(409, "You already have an active reservation for this item")

    offer.available_portions -= quantity
    reservation = Reservation(
        offer_id=offer.id,
        user_id=user.id,
        quantity=quantity,
        unit_price=offer.discount_price,
        pickup_code=make_code(),
    )
    db.add(reservation)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Could not create the reservation, please try again")
    return get_reservation(db, reservation.id)


def cancel_reservation(db: Session, reservation_id: int, user: User) -> Reservation:
    reservation = get_reservation(db, reservation_id, lock=True)
    if reservation.user_id != user.id:
        raise HTTPException(403, "This is not your reservation")
    if reservation.status != "active":
        raise HTTPException(409, "Only an active reservation can be cancelled")

    offer = get_offer(db, reservation.offer_id, lock=True)
    offer.available_portions += reservation.quantity
    reservation.status = "cancelled"
    db.commit()
    return get_reservation(db, reservation.id)


def collect_reservation(db: Session, reservation_id: int) -> Reservation:
    reservation = get_reservation(db, reservation_id, lock=True)
    if reservation.status != "active":
        raise HTTPException(409, "Only an active reservation can be collected")
    reservation.status = "collected"
    reservation.collected_at = datetime.now(timezone.utc)
    db.commit()
    return get_reservation(db, reservation.id)


def list_my(db: Session, user: User):
    stmt = select(Reservation).where(Reservation.user_id == user.id).order_by(Reservation.created_at.desc())
    return db.scalars(stmt).all()


def list_all(db: Session, status: str | None = None, code: str | None = None):
    stmt = select(Reservation).order_by(Reservation.created_at.desc())
    if status:
        stmt = stmt.where(Reservation.status == status)
    if code:
        stmt = stmt.where(Reservation.pickup_code == code.strip().upper())
    return db.scalars(stmt).all()
