import math

from app.config import get_settings

settings = get_settings()


def compute_headway(
    predicted_passengers: int,
    train_capacity: int | None = None,
) -> tuple[int, int, str]:
    """
    Computes optimal headway from predicted passenger demand.

    Formula:
        trains_required = clamp(ceil(demand / capacity), 1, MAX_FLEET)
        raw_headway     = 60 / trains_required
        headway         = clamp(raw_headway, MIN_HEADWAY, MAX_HEADWAY)

    Kochi Metro fleet = 25 trains, capacity = 975 pax/train.
    Peak 13,547 pax → 14 trains → 4-min headway (PEAK).

    Returns:
        (trains_required, headway_minutes, status_label)
    """
    capacity = train_capacity or settings.ml_train_capacity
    min_hw = settings.ml_min_headway
    max_hw = settings.ml_max_headway
    max_fleet = settings.ml_max_fleet

    if predicted_passengers <= 0:
        return 0, max_hw, "LOW"

    trains_required = math.ceil(predicted_passengers / capacity)
    trains_required = max(1, min(trains_required, max_fleet))

    raw_headway = 60 / trains_required
    headway = max(min_hw, min(max_hw, round(raw_headway)))

    if headway <= 5:
        status = "PEAK"
    elif headway <= 10:
        status = "NORMAL"
    else:
        status = "LOW"

    return trains_required, headway, status
