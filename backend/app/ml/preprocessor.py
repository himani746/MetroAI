import ast
from datetime import date

import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler

from app.ml.model_loader import N_FEATURES, SEQUENCE_LENGTH


def build_seed_window(
    scaler: MinMaxScaler,
    csv_path: str,
    target_date: date,
) -> tuple[np.ndarray, int]:
    """
    Builds the initial 24-step input window from the last 5 days of the dataset.
    Returns (current_batch shape [1, 24, 5], event_impact_level for target_date).

    Mirrors the seed-window construction in run_date_prediction.py exactly:
    - Reads last 5 rows from CSV
    - Expands hourly_breakdown
    - Takes last 24 hourly rows
    - Scales with the fitted scaler
    """
    df = pd.read_csv(csv_path)

    # Resolve event impact for the target date
    target_str = target_date.strftime("%Y-%m-%d")
    event_row = df[df["date"] == target_str]
    target_impact = int(event_row["event_impact_level"].values[0]) if not event_row.empty else 0

    # Build hourly rows from last 5 days
    hourly_rows: list[list] = []
    for _, row in df.tail(5).iterrows():
        base_date = pd.to_datetime(row["date"])
        h_data = ast.literal_eval(row["hourly_breakdown"])
        for h in h_data:
            hourly_rows.append([
                h["passengers"],
                h["hour"],
                base_date.dayofweek,
                base_date.month,
                row["event_impact_level"],
            ])

    # Take last SEQUENCE_LENGTH rows and scale
    seed = np.array(hourly_rows[-SEQUENCE_LENGTH:], dtype=float)
    scaled = scaler.transform(seed)
    return scaled.reshape(1, SEQUENCE_LENGTH, N_FEATURES), target_impact


def scale_next_step(
    scaler: MinMaxScaler,
    passengers: int,
    hour: int,
    day_of_week: int,
    month: int,
    event_impact: int,
) -> np.ndarray:
    """
    Scales a single feature row for the sliding-window update step.
    Returns shape [1, 1, N_FEATURES].
    """
    row = np.array([[passengers, hour, day_of_week, month, event_impact]], dtype=float)
    scaled = scaler.transform(row)
    return scaled.reshape(1, 1, N_FEATURES)
