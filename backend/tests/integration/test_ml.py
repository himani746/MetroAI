from datetime import date
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from httpx import AsyncClient


@pytest.fixture
async def operator_headers(client: AsyncClient):
    await client.post("/api/v1/auth/register", json={
        "name": "Operator",
        "email": "operator@test.com",
        "password": "password123",
        "role": "operator",
    })
    resp = await client.post("/api/v1/auth/login", json={
        "email": "operator@test.com",
        "password": "password123",
    })
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


async def test_optimize_headway_peak(client: AsyncClient, operator_headers):
    resp = await client.post(
        "/api/v1/ml/optimize-headway",
        json={"predicted_passengers": 12000},
        headers=operator_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "PEAK"
    assert data["headway_minutes"] <= 5
    assert data["trains_required"] == 12


async def test_optimize_headway_low(client: AsyncClient, operator_headers):
    resp = await client.post(
        "/api/v1/ml/optimize-headway",
        json={"predicted_passengers": 100},
        headers=operator_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "LOW"


async def test_optimize_headway_custom_capacity(client: AsyncClient, operator_headers):
    resp = await client.post(
        "/api/v1/ml/optimize-headway",
        json={"predicted_passengers": 1000, "train_capacity": 500},
        headers=operator_headers,
    )
    assert resp.status_code == 200
    assert resp.json()["trains_required"] == 2


async def test_optimize_headway_requires_auth(client: AsyncClient):
    resp = await client.post(
        "/api/v1/ml/optimize-headway",
        json={"predicted_passengers": 500},
    )
    assert resp.status_code == 401


async def test_predict_demand_model_unavailable(client: AsyncClient, operator_headers):
    """When model is not loaded, endpoint returns 503."""
    with patch("app.ml.model_loader.ModelLoader.is_ready", return_value=False):
        resp = await client.post(
            "/api/v1/ml/predict-demand",
            json={"hour": 8, "day_of_week": 0, "month": 1, "event_impact_level": 0},
            headers=operator_headers,
        )
    assert resp.status_code == 503
