import pytest
from app.websocket.simulation import _tick, _to_ws_payload, TOTAL_STATIONS


def _make_train(train_id="KM-101", station_index=5, direction=1, status="at_station", progress=0, occupancy=50):
    return {
        "train_id": train_id,
        "station_index": station_index,
        "direction": direction,
        "status": status,
        "progress": progress,
        "occupancy": occupancy,
    }


def test_at_station_train_may_depart():
    """After enough ticks, an at-station train should eventually depart."""
    train = _make_train(status="at_station")
    departed = False
    for _ in range(50):
        result = _tick([dict(train)])
        if result[0]["status"] == "moving":
            departed = True
            break
    assert departed, "Train never departed after 50 ticks"


def test_moving_train_advances_progress():
    train = _make_train(status="moving", progress=0)
    result = _tick([dict(train)])
    assert result[0]["progress"] > 0


def test_moving_train_arrives_at_next_station():
    train = _make_train(status="moving", progress=95, station_index=5, direction=1)
    result = _tick([dict(train)])
    assert result[0]["status"] == "at_station"
    assert result[0]["station_index"] == 6
    assert result[0]["progress"] == 0


def test_train_reverses_at_tripunithura_terminal():
    train = _make_train(status="moving", progress=95, station_index=TOTAL_STATIONS - 2, direction=1)
    result = _tick([dict(train)])
    assert result[0]["direction"] == -1
    assert result[0]["station_index"] == TOTAL_STATIONS - 1


def test_train_reverses_at_aluva():
    train = _make_train(status="moving", progress=95, station_index=1, direction=-1)
    result = _tick([dict(train)])
    assert result[0]["direction"] == 1
    assert result[0]["station_index"] == 0


def test_to_ws_payload_direction_string():
    trains = [_make_train(direction=1), _make_train(train_id="KM-202", direction=-1)]
    payload = _to_ws_payload(trains)
    assert payload[0]["direction"] == "tripunithura"
    assert payload[1]["direction"] == "aluva"


def test_to_ws_payload_progress_zero_when_at_station():
    train = _make_train(status="at_station", progress=50)
    payload = _to_ws_payload([train])
    assert payload[0]["progress"] == 0


def test_to_ws_payload_progress_nonzero_when_moving():
    train = _make_train(status="moving", progress=47)
    payload = _to_ws_payload([train])
    assert payload[0]["progress"] == 47
