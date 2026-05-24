import json
from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient


@pytest.fixture
async def operator_headers(client: AsyncClient):
    await client.post("/api/v1/auth/register", json={
        "name": "Operator",
        "email": "op@test.com",
        "password": "password123",
        "role": "operator",
    })
    resp = await client.post("/api/v1/auth/login", json={
        "email": "op@test.com",
        "password": "password123",
    })
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


@pytest.fixture
async def admin_headers(client: AsyncClient):
    await client.post("/api/v1/auth/register", json={
        "name": "Admin",
        "email": "admin@test.com",
        "password": "password123",
        "role": "admin",
    })
    resp = await client.post("/api/v1/auth/login", json={
        "email": "admin@test.com",
        "password": "password123",
    })
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


# ── Alert tests ───────────────────────────────────────────────────────────────

async def test_list_alerts_public(client: AsyncClient):
    resp = await client.get("/api/v1/alerts")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


async def test_create_alert_operator(client: AsyncClient, operator_headers):
    with patch("app.services.alert_service.broadcaster.publish_alert_created", new_callable=AsyncMock):
        resp = await client.post(
            "/api/v1/alerts",
            json={
                "type": "delay",
                "severity": "warning",
                "message": "Test delay alert",
                "station_id": None,
            },
            headers=operator_headers,
        )
    assert resp.status_code == 201
    data = resp.json()
    assert data["type"] == "delay"
    assert data["severity"] == "warning"
    assert data["is_resolved"] is False


async def test_create_alert_requires_auth(client: AsyncClient):
    resp = await client.post(
        "/api/v1/alerts",
        json={"type": "system", "severity": "info", "message": "Test"},
    )
    assert resp.status_code == 401


async def test_resolve_alert(client: AsyncClient, operator_headers):
    with patch("app.services.alert_service.broadcaster.publish_alert_created", new_callable=AsyncMock):
        create = await client.post(
            "/api/v1/alerts",
            json={"type": "system", "severity": "info", "message": "Resolve me"},
            headers=operator_headers,
        )
    alert_id = create.json()["id"]

    with patch("app.services.alert_service.broadcaster.publish_alert_resolved", new_callable=AsyncMock):
        resp = await client.patch(
            f"/api/v1/alerts/{alert_id}/resolve",
            headers=operator_headers,
        )
    assert resp.status_code == 200
    assert resp.json()["is_resolved"] is True
    assert resp.json()["resolved_at"] is not None


async def test_get_alert_not_found(client: AsyncClient):
    resp = await client.get("/api/v1/alerts/99999")
    assert resp.status_code == 404


# ── Journey planner tests ─────────────────────────────────────────────────────

async def test_journey_plan_requires_seeded_stations(client: AsyncClient):
    """Without seeded stations, should return 404."""
    resp = await client.post(
        "/api/v1/journey/plan",
        json={"from_station": "Aluva", "to_station": "Vyttila"},
    )
    assert resp.status_code == 404


async def test_journey_plan_same_station_rejected(client: AsyncClient):
    resp = await client.post(
        "/api/v1/journey/plan",
        json={"from_station": "Aluva", "to_station": "Aluva"},
    )
    assert resp.status_code == 422


async def test_journey_eta_no_simulation_state(client: AsyncClient):
    """Without Redis simulation state, should return 404."""
    resp = await client.get(
        "/api/v1/journey/eta",
        params={"station": "Edapally", "direction": "tripunithura"},
    )
    assert resp.status_code == 404


async def test_journey_eta_invalid_direction(client: AsyncClient):
    resp = await client.get(
        "/api/v1/journey/eta",
        params={"station": "Edapally", "direction": "invalid"},
    )
    assert resp.status_code == 422
