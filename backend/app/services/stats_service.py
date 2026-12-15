from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Offer, Reservation
from app.schemas.stats import StatsOut, TopOffer


def get_stats(db: Session) -> StatsOut:
    collected = Reservation.status == "collected"
    revenue_sum = func.sum(Reservation.quantity * Reservation.unit_price)
    portions_sum = func.sum(Reservation.quantity)

    revenue, portions = db.execute(
        select(func.coalesce(revenue_sum, 0), func.coalesce(portions_sum, 0)).where(collected)
    ).one()

    active_reservations = db.scalar(
        select(func.count()).select_from(Reservation).where(Reservation.status == "active")
    )
    active_offers = db.scalar(
        select(func.count())
        .select_from(Offer)
        .where(Offer.available_portions > 0, Offer.pickup_deadline > func.now())
    )

    top_rows = db.execute(
        select(Offer.title, portions_sum, revenue_sum)
        .join(Reservation, Reservation.offer_id == Offer.id)
        .where(collected)
        .group_by(Offer.id, Offer.title)
        .order_by(portions_sum.desc())
        .limit(5)
    ).all()

    return StatsOut(
        revenue=revenue,
        collected_portions=portions,
        active_reservations=active_reservations,
        active_offers=active_offers,
        top_offers=[TopOffer(title=t, portions=p, revenue=r) for t, p, r in top_rows],
    )
