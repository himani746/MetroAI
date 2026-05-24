import pytest
from unittest.mock import patch

from app.ml.headway_optimizer import compute_headway


# Patch settings so tests don't require a .env file
@pytest.fixture(autouse=True)
def mock_settings():
    with patch("app.ml.headway_optimizer.settings") as s:
        s.ml_train_capacity = 1000
        s.ml_min_headway = 3
        s.ml_max_headway = 15
        yield s


def test_zero_passengers_returns_max_headway():
    trains, headway, status = compute_headway(0)
    assert headway == 15
    assert status == "LOW"
    assert trains == 0


def test_peak_demand():
    # 480 passengers → ceil(480/1000) = 1 train → 60/1 = 60 → clamped to 15? No.
    # Actually 480 < 1000 so 1 train, headway = 60 → clamped to 15 → LOW
    # For PEAK we need headway <= 5 → trains >= 12 → demand >= 12000
    trains, headway, status = compute_headway(12000)
    assert headway <= 5
    assert status == "PEAK"
    assert trains == 12


def test_normal_demand():
    # 6 trains → headway = 10 → NORMAL
    trains, headway, status = compute_headway(6000)
    assert headway == 10
    assert status == "NORMAL"
    assert trains == 6


def test_low_demand():
    trains, headway, status = compute_headway(500)
    assert headway == 15   # clamped to MAX
    assert status == "LOW"


def test_headway_never_below_min():
    # Extreme demand — headway must not go below MIN_HEADWAY (3)
    _, headway, _ = compute_headway(999999)
    assert headway >= 3


def test_headway_never_above_max():
    _, headway, _ = compute_headway(1)
    assert headway <= 15


def test_custom_capacity():
    # With capacity=500, 1000 passengers → 2 trains → headway = 30 → clamped to 15
    trains, headway, status = compute_headway(1000, train_capacity=500)
    assert trains == 2
    assert headway == 15
