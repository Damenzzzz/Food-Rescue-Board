from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.database import Base
from app.models import Offer, Reservation, User

if not settings.test_database_url or settings.test_database_url == settings.database_url:
    pytest.skip("TEST_DATABASE_URL must be set and differ from DATABASE_URL", allow_module_level=True)

engine = create_engine(settings.test_database_url)
Session = sessionmaker(bind=engine, expire_on_commit=False)


@pytest.fixture
def session():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    s = Session()
    yield s
    s.close()


def make_user(session, email, role="customer"):
    user = User(email=email, full_name=email.split("@")[0], password_hash="not-used", role=role)
    session.add(user)
    session.commit()
    return user


def make_offer(session, baker, **overrides):
    data = {
        "baker_id": baker.id,
        "title": "Almond Croissant",
        "image": "croissant.jpg",
        "original_price": 900,
        "discount_price": 450,
        "total_portions": 5,
        "available_portions": 5,
        "pickup_deadline": datetime.now(timezone.utc) + timedelta(hours=3),
    }
    data.update(overrides)
    offer = Offer(**data)
    session.add(offer)
    session.commit()
    return offer


def make_reservation(session, offer, user, code, status="active"):
    reservation = Reservation(
        offer_id=offer.id, user_id=user.id, quantity=1, unit_price=offer.discount_price, pickup_code=code, status=status
    )
    session.add(reservation)
    session.commit()
    return reservation


def test_unknown_role_rejected(session):
    with pytest.raises(IntegrityError):
        make_user(session, "admin@mail.kz", role="admin")


def test_discount_must_be_lower_than_price(session):
    baker = make_user(session, "baker@bakery.kz", "baker")
    with pytest.raises(IntegrityError):
        make_offer(session, baker, discount_price=900)


def test_available_portions_cannot_exceed_total(session):
    baker = make_user(session, "baker@bakery.kz", "baker")
    with pytest.raises(IntegrityError):
        make_offer(session, baker, available_portions=6)


def test_available_portions_cannot_be_negative(session):
    baker = make_user(session, "baker@bakery.kz", "baker")
    with pytest.raises(IntegrityError):
        make_offer(session, baker, available_portions=-1)


def test_one_active_reservation_per_user_and_offer(session):
    baker = make_user(session, "baker@bakery.kz", "baker")
    customer = make_user(session, "aru@mail.kz")
    offer = make_offer(session, baker)
    make_reservation(session, offer, customer, "AAAAAA", status="cancelled")
    make_reservation(session, offer, customer, "BBBBBB", status="active")
    with pytest.raises(IntegrityError):
        make_reservation(session, offer, customer, "CCCCCC", status="active")


def test_pickup_code_is_unique(session):
    baker = make_user(session, "baker@bakery.kz", "baker")
    aru = make_user(session, "aru@mail.kz")
    dana = make_user(session, "dana@mail.kz")
    offer = make_offer(session, baker)
    make_reservation(session, offer, aru, "SAME11")
    with pytest.raises(IntegrityError):
        make_reservation(session, offer, dana, "SAME11")