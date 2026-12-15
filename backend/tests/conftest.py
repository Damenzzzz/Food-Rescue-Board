from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.database import Base, get_db
from app.main import app
from app.models import User
from app.security import hash_password

if not settings.test_database_url:
    pytest.exit("TEST_DATABASE_URL is not set in .env", returncode=1)

if settings.test_database_url == settings.database_url:
    pytest.exit("TEST_DATABASE_URL must differ from DATABASE_URL", returncode=1)

engine = create_engine(settings.test_database_url)
TestSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

PASSWORD = "password123"


def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def db():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    session = TestSession()
    yield session
    session.close()


@pytest.fixture
def client(db):
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def create_user(db, email, role):
    user = User(email=email, full_name=email.split("@")[0], password_hash=hash_password(PASSWORD), role=role)
    db.add(user)
    db.commit()
    return user


def login(client, email):
    response = client.post("/api/auth/login", json={"email": email, "password": PASSWORD})
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture
def users(client, db):
    emails = {
        "owner": ("owner@bakery.kz", "owner"),
        "baker": ("baker@bakery.kz", "baker"),
        "baker2": ("baker2@bakery.kz", "baker"),
        "cashier": ("cashier@bakery.kz", "cashier"),
        "customer": ("aru@mail.kz", "customer"),
        "customer2": ("dana@mail.kz", "customer"),
    }
    headers = {}
    for key, (email, role) in emails.items():
        create_user(db, email, role)
        headers[key] = login(client, email)
    return headers


def offer_payload(**overrides):
    data = {
        "title": "Almond Croissant",
        "description": "Fresh, baked this morning",
        "image": "croissant.jpg",
        "original_price": 900,
        "discount_price": 450,
        "total_portions": 5,
        "pickup_deadline": (datetime.now(timezone.utc) + timedelta(hours=3)).isoformat(),
    }
    data.update(overrides)
    return data


@pytest.fixture
def offer(client, users):
    response = client.post("/api/offers", json=offer_payload(), headers=users["baker"])
    return response.json()
