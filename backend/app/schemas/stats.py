from pydantic import BaseModel


class TopOffer(BaseModel):
    title: str
    portions: int
    revenue: int


class StatsOut(BaseModel):
    revenue: int
    collected_portions: int
    active_reservations: int
    active_offers: int
    top_offers: list[TopOffer]
