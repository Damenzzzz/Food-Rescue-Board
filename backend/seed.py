import secrets
from datetime import datetime, timedelta, timezone

from argon2 import PasswordHasher
from sqlalchemy import select

from app.database import SessionLocal
from app.models import Offer, Reservation, User
PASSWORD = "password123"
CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"

USERS = [
    ("islambek@sweetrescue.kz", "Islambek", "owner"),
    ("asem@sweetrescue.kz", "Asem", "baker"),
    ("yeraly@sweetrescue.kz", "Yeraly", "cashier"),
    ("aru@mail.kz", "Aru", "customer"),
    ("dana@mail.kz", "Dana", "customer"),
]

OFFERS = [
    ("Almond Croissant", "Flaky butter croissant baked this morning", "croissant.jpg", 900, 450, 12, 4),
    ("New York Cheesecake", "A slice of classic cheesecake", "cheesecake.jpg", 1800, 900, 6, 3),
    ("Vanilla Cupcake", "With mascarpone cream", "cupcake.jpg", 1100, 550, 10, 5),
    ("Glazed Donut", "Strawberry glaze and sprinkles", "donut.jpg", 700, 300, 15, 4),
    ("Chocolate Chip Cookies", "Set of three", "cookies.jpg", 1200, 600, 8, 6),
    ("French Baguette", "Crispy baguette of the day", "baguette.jpg", 600, 250, 7, 3),
    ("Honey Cake", "A slice of homemade medovik", "honey-cake.jpg", 1500, 700, 5, 2),
    ("Cherry Pie", "Pickup deadline has already passed", "cherry-pie.jpg", 1300, 500, 4, -2),
]


def make_code():
    return "".join(secrets.choice(CODE_ALPHABET) for _ in range(6))


def main():
    db = SessionLocal()
    if db.scalar(select(User).where(User.email == USERS[0][0])):
        print("Demo data already exists")
        return

    hasher = PasswordHasher()
    users = {}
    for email, name, role in USERS:
        user = User(email=email, full_name=name, password_hash=hasher.hash(PASSWORD), role=role)
        db.add(user)
        users[email] = user
    db.flush()

    now = datetime.now(timezone.utc)
    baker = users["asem@sweetrescue.kz"]
    offers = []
    for title, description, image, price, discount, portions, hours in OFFERS:
        offer = Offer(
            baker_id=baker.id,
            title=title,
            description=description,
            image=image,
            original_price=price,
            discount_price=discount,
            total_portions=portions,
            available_portions=portions,
            pickup_deadline=now + timedelta(hours=hours),
        )
        db.add(offer)
        offers.append(offer)
    db.flush()

    aru = users["aru@mail.kz"]
    dana = users["dana@mail.kz"]
    demo = [
        (offers[0], aru, 2, "collected"),
        (offers[1], dana, 1, "collected"),
        (offers[3], aru, 3, "collected"),
        (offers[2], dana, 2, "active"),
        (offers[4], aru, 1, "active"),
    ]
    for offer, user, quantity, status in demo:
        offer.available_portions -= quantity
        db.add(
            Reservation(
                offer_id=offer.id,
                user_id=user.id,
                quantity=quantity,
                unit_price=offer.discount_price,
                pickup_code=make_code(),
                status=status,
                collected_at=now if status == "collected" else None,
            )
        )

    db.commit()
    db.close()
    print("Demo data created, password for all accounts:", PASSWORD)


if __name__ == "__main__":
    main()