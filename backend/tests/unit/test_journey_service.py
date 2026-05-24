import pytest
from app.services.journey_service import _calculate_fare


@pytest.mark.parametrize("stops,expected_fare", [
    (1,  10),
    (2,  10),
    (3,  20),
    (5,  20),
    (6,  30),
    (8,  30),
    (9,  40),
    (12, 40),
    (13, 50),
    (17, 50),
    (18, 60),
    (24, 60),
])
def test_fare_calculation(stops, expected_fare):
    assert _calculate_fare(stops) == expected_fare
