from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StrictInt, computed_field

Status = Literal["active", "cancelled", "collected"]


class ReservationCreate(BaseModel):
    quantity: Annotated[StrictInt, Field(gt=0, le=1000)]


class ReservationOffer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    image: str
    pickup_deadline: datetime


class ReservationCustomer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: str


class ReservationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    quantity: int
    unit_price: int
    pickup_code: str
    status: Status
    created_at: datetime
    collected_at: datetime | None
    offer: ReservationOffer
    user: ReservationCustomer

    @computed_field
    @property
    def total_price(self) -> int:
        return self.quantity * self.unit_price
