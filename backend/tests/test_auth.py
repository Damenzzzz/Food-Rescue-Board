def test_register_success(client):
    response = client.post(
        "/api/auth/register",
        json={"email": "new@mail.kz", "full_name": "New Customer", "password": "password123"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "new@mail.kz"
    assert data["role"] == "customer"
    assert "password" not in data and "password_hash" not in data


def test_register_ignores_role_from_client(client):
    response = client.post(
        "/api/auth/register",
        json={"email": "hacker@mail.kz", "full_name": "Hacker", "password": "password123", "role": "owner"},
    )
    assert response.status_code == 201
    assert response.json()["role"] == "customer"


def test_register_duplicate_email(client):
    body = {"email": "same@mail.kz", "full_name": "Same", "password": "password123"}
    client.post("/api/auth/register", json=body)
    response = client.post("/api/auth/register", json=body)
    assert response.status_code == 409


def test_login_success(client):
    client.post(
        "/api/auth/register",
        json={"email": "login@mail.kz", "full_name": "Login", "password": "password123"},
    )
    response = client.post("/api/auth/login", json={"email": "login@mail.kz", "password": "password123"})
    assert response.status_code == 200
    token = response.json()["access_token"]
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "login@mail.kz"


def test_login_wrong_password(client):
    client.post(
        "/api/auth/register",
        json={"email": "wrong@mail.kz", "full_name": "Wrong", "password": "password123"},
    )
    response = client.post("/api/auth/login", json={"email": "wrong@mail.kz", "password": "badpassword"})
    assert response.status_code == 401


def test_protected_request_without_token(client):
    assert client.get("/api/auth/me").status_code == 401
    assert client.post("/api/offers", json={}).status_code == 401


def test_protected_request_with_bad_token(client):
    response = client.get("/api/auth/me", headers={"Authorization": "Bearer not-a-real-token"})
    assert response.status_code == 401
