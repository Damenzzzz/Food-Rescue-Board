from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Offer, Reservation
from app.schemas.stats import StatsOut, TopOffer


def get_stats(db: Session) -> StatsOut:
    collected = db.scalars(select(Reservation).where(Reservation.status == "collected")).all()

    revenue = 0
    portions = 0
    by_offer = {}
    for r in collected:
        revenue += r.quantity * r.unit_price
        portions += r.quantity
        if r.offer_id not in by_offer:
            by_offer[r.offer_id] = {"title": r.offer.title, "portions": 0, "revenue": 0}
        by_offer[r.offer_id]["portions"] += r.quantity
        by_offer[r.offer_id]["revenue"] += r.quantity * r.unit_price

    top = sorted(by_offer.values(), key=lambda item: item["portions"], reverse=True)[:5]

    active_reservations = db.scalar(select(func.count(Reservation.id)).where(Reservation.status == "active"))
    active_offers = db.scalar(
        select(func.count(Offer.id)).where(Offer.available_portions > 0, Offer.pickup_deadline > func.now())
    )

    return StatsOut(
        revenue=revenue,
        collected_portions=portions,
        active_reservations=active_reservations,
        active_offers=active_offers,
        top_offers=[TopOffer(**item) for item in top],
    )
