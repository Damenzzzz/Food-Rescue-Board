from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.user import User


class Offer(Base):
    __tablename__ = "offers"
    __table_args__ = (
        CheckConstraint("original_price > 0", name="ck_offers_original_price"),
        CheckConstraint("discount_price > 0 AND discount_price < original_price", name="ck_offers_discount_price"),
        CheckConstraint("total_portions > 0", name="ck_offers_total_portions"),
        CheckConstraint(
            "available_portions >= 0 AND available_portions <= total_portions",
            name="ck_offers_available_portions",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    baker_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    title: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(Text, default="", server_default="")
    image: Mapped[str] = mapped_column(String(100))
    original_price: Mapped[int]
    discount_price: Mapped[int]
    total_portions: Mapped[int]
    available_portions: Mapped[int]
    pickup_deadline: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    baker: Mapped[User] = relationship(lazy="joined", innerjoin=True)