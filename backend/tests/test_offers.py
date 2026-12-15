from tests.conftest import offer_payload


def test_create_offer_success(client, users):
    response = client.post("/api/offers", json=offer_payload(), headers=users["baker"])
    assert response.status_code == 201
    data = response.json()
    assert data["available_portions"] == 5
    assert data["baker"]["full_name"] == "baker"


def test_customer_cannot_create_offer(client, users):
    response = client.post("/api/offers", json=offer_payload(), headers=users["customer"])
    assert response.status_code == 403


def test_other_baker_cannot_edit_offer(client, users, offer):
    response = client.patch(f"/api/offers/{offer['id']}", json={"title": "Not mine"}, headers=users["baker2"])
    assert response.status_code == 403
    response = client.delete(f"/api/offers/{offer['id']}", headers=users["baker2"])
    assert response.status_code == 403


def test_owner_can_edit_any_offer(client, users, offer):
    response = client.patch(f"/api/offers/{offer['id']}", json={"discount_price": 400}, headers=users["owner"])
    assert response.status_code == 200
    assert response.json()["discount_price"] == 400


def test_invalid_offer_rejected(client, users):
    bad_price = offer_payload(discount_price=1000)
    assert client.post("/api/offers", json=bad_price, headers=users["baker"]).status_code == 422
    past = offer_payload(pickup_deadline="2020-01-01T10:00:00Z")
    assert client.post("/api/offers", json=past, headers=users["baker"]).status_code == 422
    bad_image = offer_payload(image="../../etc/passwd")
    assert client.post("/api/offers", json=bad_image, headers=users["baker"]).status_code == 422


def test_cannot_reduce_portions_below_reserved(client, users, offer):
    client.post(f"/api/offers/{offer['id']}/reservations", json={"quantity": 3}, headers=users["customer"])
    response = client.patch(f"/api/offers/{offer['id']}", json={"total_portions": 2}, headers=users["baker"])
    assert response.status_code == 409
    response = client.patch(f"/api/offers/{offer['id']}", json={"total_portions": 8}, headers=users["baker"])
    assert response.status_code == 200
    assert response.json()["available_portions"] == 5


def test_delete_offer(client, users, offer):
    response = client.delete(f"/api/offers/{offer['id']}", headers=users["baker"])
    assert response.status_code == 204
    assert client.get(f"/api/offers/{offer['id']}").status_code == 404


def test_cannot_delete_offer_with_active_reservation(client, users, offer):
    client.post(f"/api/offers/{offer['id']}/reservations", json={"quantity": 1}, headers=users["customer"])
    response = client.delete(f"/api/offers/{offer['id']}", headers=users["baker"])
    assert response.status_code == 409
