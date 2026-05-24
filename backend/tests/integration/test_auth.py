import pytest
from httpx import AsyncClient


@pytest.fixture
async def registered_user(client: AsyncClient):
    resp = await client.post("/api/v1/auth/register", json={
        "name": "Test Admin",
        "email": "admin@test.com",
        "password": "securepass1",
        "role": "admin",
    })
    assert resp.status_code == 201
    return resp.json()


@pytest.fixture
async def auth_headers(client: AsyncClient, registered_user):
    resp = await client.post("/api/v1/auth/login", json={
        "email": "admin@test.com",
        "password": "securepass1",
    })
    assert resp.status_code == 200
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


async def test_register_success(client: AsyncClient):
    resp = await client.post("/api/v1/auth/register", json={
        "name": "New User",
        "email": "new@test.com",
        "password": "password123",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "new@test.com"
    assert "password" not in data
    assert "password_hash" not in data


async def test_register_duplicate_email(client: AsyncClient, registered_user):
    resp = await client.post("/api/v1/auth/register", json={
        "name": "Duplicate",
        "email": "admin@test.com",
        "password": "password123",
    })
    assert resp.status_code == 409


async def test_login_success(client: AsyncClient, registered_user):
    resp = await client.post("/api/v1/auth/login", json={
        "email": "admin@test.com",
        "password": "securepass1",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert data["role"] == "admin"


async def test_login_wrong_password(client: AsyncClient, registered_user):
    resp = await client.post("/api/v1/auth/login", json={
        "email": "admin@test.com",
        "password": "wrongpassword",
    })
    assert resp.status_code == 401


async def test_me_authenticated(client: AsyncClient, auth_headers):
    resp = await client.get("/api/v1/auth/me", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["email"] == "admin@test.com"


async def test_me_unauthenticated(client: AsyncClient):
    resp = await client.get("/api/v1/auth/me")
    assert resp.status_code == 401


async def test_protected_route_wrong_role(client: AsyncClient):
    # Register a commuter
    await client.post("/api/v1/auth/register", json={
        "name": "Commuter",
        "email": "commuter@test.com",
        "password": "password123",
        "role": "commuter",
    })
    login = await client.post("/api/v1/auth/login", json={
        "email": "commuter@test.com",
        "password": "password123",
    })
    token = login.json()["access_token"]
    # Commuter tries to create a station — should be 403
    resp = await client.post(
        "/api/v1/stations",
        json={"name": "Test", "latitude": 10.0, "longitude": 76.0, "sequence_order": 99},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 403
