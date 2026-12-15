from datetime import datetime, timedelta, timezone
from threading import Thread

from fastapi.testclient import TestClient
from sqlalchemy import update

from app.main import app
from app.models import Offer


def reserve(client, offer_id, quantity, headers):
    return client.post(f"/api/offers/{offer_id}/reservations", json={"quantity": quantity}, headers=headers)


def test_reservation_success(client, users, offer):
    response = reserve(client, offer["id"], 2, users["customer"])
    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "active"
    assert data["unit_price"] == 450
    assert data["total_price"] == 900
    assert len(data["pickup_code"]) == 6
    assert client.get(f"/api/offers/{offer['id']}").json()["available_portions"] == 3


def test_overbooking_rejected(client, users, offer):
    assert reserve(client, offer["id"], 3, users["customer"]).status_code == 201
    response = reserve(client, offer["id"], 3, users["customer2"])
    assert response.status_code == 409
    assert client.get(f"/api/offers/{offer['id']}").json()["available_portions"] == 2


def test_non_integer_quantity_rejected(client, users, offer):
    assert reserve(client, offer["id"], 1.5, users["customer"]).status_code == 422
    assert reserve(client, offer["id"], 0, users["customer"]).status_code == 422
    assert reserve(client, offer["id"], -2, users["customer"]).status_code == 422


def test_expired_offer_rejected(client, db, users, offer):
    db.execute(
        update(Offer)
        .where(Offer.id == offer["id"])
        .values(pickup_deadline=datetime.now(timezone.utc) - timedelta(hours=1))
    )
    db.commit()
    response = reserve(client, offer["id"], 1, users["customer"])
    assert response.status_code == 409


def test_staff_cannot_reserve(client, users, offer):
    assert reserve(client, offer["id"], 1, users["baker"]).status_code == 403
    assert reserve(client, offer["id"], 1, users["owner"]).status_code == 403


def test_duplicate_active_reservation_rejected(client, users, offer):
    assert reserve(client, offer["id"], 1, users["customer"]).status_code == 201
    assert reserve(client, offer["id"], 1, users["customer"]).status_code == 409


def test_cancel_restores_portions(client, users, offer):
    reservation = reserve(client, offer["id"], 3, users["customer"]).json()
    response = client.post(f"/api/reservations/{reservation['id']}/cancel", headers=users["customer"])
    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    assert client.get(f"/api/offers/{offer['id']}").json()["available_portions"] == 5
    again = client.post(f"/api/reservations/{reservation['id']}/cancel", headers=users["customer"])
    assert again.status_code == 409
    assert reserve(client, offer["id"], 5, users["customer"]).status_code == 201


def test_cannot_cancel_foreign_reservation(client, users, offer):
    reservation = reserve(client, offer["id"], 1, users["customer"]).json()
    response = client.post(f"/api/reservations/{reservation['id']}/cancel", headers=users["customer2"])
    assert response.status_code == 403


def test_cashier_collects_reservation(client, users, offer):
    reservation = reserve(client, offer["id"], 2, users["customer"]).json()
    assert client.post(f"/api/reservations/{reservation['id']}/collect", headers=users["customer"]).status_code == 403
    response = client.post(f"/api/reservations/{reservation['id']}/collect", headers=users["cashier"])
    assert response.status_code == 200
    assert response.json()["status"] == "collected"
    assert client.post(f"/api/reservations/{reservation['id']}/collect", headers=users["cashier"]).status_code == 409
    found = client.get(f"/api/reservations?code={reservation['pickup_code']}", headers=users["cashier"]).json()
    assert len(found) == 1


def test_stats_only_for_owner(client, users, offer):
    reservation = reserve(client, offer["id"], 2, users["customer"]).json()
    client.post(f"/api/reservations/{reservation['id']}/collect", headers=users["cashier"])
    assert client.get("/api/stats", headers=users["baker"]).status_code == 403
    assert client.get("/api/stats", headers=users["cashier"]).status_code == 403
    stats = client.get("/api/stats", headers=users["owner"]).json()
    assert stats["revenue"] == 900
    assert stats["collected_portions"] == 2


def test_owner_changes_roles(client, users):
    staff = client.get("/api/users", headers=users["owner"]).json()
    customer = next(u for u in staff if u["email"] == "dana@mail.kz")
    response = client.patch(f"/api/users/{customer['id']}/role", json={"role": "baker"}, headers=users["owner"])
    assert response.status_code == 200
    assert response.json()["role"] == "baker"
    assert client.get("/api/users", headers=users["baker"]).status_code == 403


def test_concurrent_reservations_do_not_overbook(client, users, offer):
    results = []

    def worker(headers):
        with TestClient(app) as c:
            results.append(reserve(c, offer["id"], 3, headers).status_code)

    threads = [Thread(target=worker, args=(users[key],)) for key in ("customer", "customer2")]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert sorted(results) == [201, 409]
    assert client.get(f"/api/offers/{offer['id']}").json()["available_portions"] == 2
