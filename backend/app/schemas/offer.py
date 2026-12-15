from datetime import datetime, timezone
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StrictInt, computed_field, field_validator, model_validator

from app.schemas.user import UserShort

IMAGE_PATTERN = r"^[a-z0-9-]+\.(svg|jpg|jpeg|png|webp)$"

Price = Annotated[StrictInt, Field(gt=0, le=1_000_000)]
Portions = Annotated[StrictInt, Field(gt=0, le=1000)]


def to_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value


def check_future(value: datetime) -> datetime:
    value = to_utc(value)
    if value <= datetime.now(timezone.utc):
        raise ValueError("Pickup deadline must be in the future")
    return value


class OfferCreate(BaseModel):
    title: str = Field(min_length=2, max_length=100)
    description: str = Field(default="", max_length=1000)
    image: str = Field(pattern=IMAGE_PATTERN, max_length=100)
    original_price: Price
    discount_price: Price
    total_portions: Portions
    pickup_deadline: datetime

    @field_validator("pickup_deadline")
    @classmethod
    def deadline_in_future(cls, value):
        return check_future(value)

    @model_validator(mode="after")
    def discount_less_than_price(self):
        if self.discount_price >= self.original_price:
            raise ValueError("Discount price must be lower than the original price")
        return self


class OfferUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=1000)
    image: str | None = Field(default=None, pattern=IMAGE_PATTERN, max_length=100)
    original_price: Price | None = None
    discount_price: Price | None = None
    total_portions: Portions | None = None
    pickup_deadline: datetime | None = None

    @field_validator("pickup_deadline")
    @classmethod
    def deadline_in_future(cls, value):
        if value is None:
            return value
        return check_future(value)


class OfferOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    image: str
    original_price: int
    discount_price: int
    total_portions: int
    available_portions: int
    pickup_deadline: datetime
    created_at: datetime
    baker: UserShort

    @computed_field
    @property
    def is_expired(self) -> bool:
        return self.pickup_deadline <= datetime.now(timezone.utc)
