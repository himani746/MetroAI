import asyncio
from datetime import date

import numpy as np

from app.config import get_settings
from app.core.exceptions import ServiceUnavailableException
from app.core.logging import get_logger
from app.ml.headway_optimizer import compute_headway
from app.ml.model_loader import ModelLoader, N_FEATURES, SEQUENCE_LENGTH
from app.ml.preprocessor import build_seed_window, scale_next_step
from app.ml.schemas import DayForecastResponse, HourlyPrediction, PredictDemandResponse

logger = get_logger(__name__)
settings = get_settings()

# Operational hours — metro runs 06:00–23:00
OPERATIONAL_HOURS = range(6, 24)

# Path to the dataset — resolved from config (ML_CSV_PATH env var, default /app/metro_data_with_events.csv)
_CSV_PATH = settings.ml_csv_path


def _run_day_forecast(
    model,
    scaler,
    model_version: str,
    target_date: date,
    event_impact_level: int,
) -> DayForecastResponse:
    """
    Synchronous 24-step recursive forecast.
    Runs inside a thread pool executor — never call directly from async context.

    Mirrors predict_date() from run_date_prediction.py exactly.
    """
    import pandas as pd

    target_dt = pd.Timestamp(target_date)

    # Build seed window from last 5 days of dataset
    current_batch, resolved_impact = build_seed_window(scaler, _CSV_PATH, target_date)

    # Use caller-supplied impact if provided, else use dataset value
    effective_impact = event_impact_level if event_impact_level > 0 else resolved_impact

    hourly_results: list[HourlyPrediction] = []

    for h in range(24):
        # Step 1: predict next scaled passenger value
        pred_scaled = model.predict(current_batch, verbose=0)[0, 0]

        # Step 2: inverse transform to raw passenger count
        dummy = np.zeros((1, N_FEATURES))
        dummy[0, 0] = pred_scaled
        passengers = max(0, int(scaler.inverse_transform(dummy)[0, 0]))

        # Step 3: compute headway for operational hours only
        if h in OPERATIONAL_HOURS:
            trains_req, headway, status = compute_headway(passengers)
            hourly_results.append(HourlyPrediction(
                hour=h,
                predicted_passengers=passengers,
                predicted_headway_minutes=headway,
                trains_required=trains_req,
                status=status,
                event_impact_level=effective_impact,
            ))

        # Step 4: slide window forward with this hour's features
        next_step = scale_next_step(
            scaler,
            passengers=passengers,
            hour=h,
            day_of_week=target_dt.dayofweek,
            month=target_dt.month,
            event_impact=effective_impact,
        )
        current_batch = np.append(current_batch[:, 1:, :], next_step, axis=1)

    peak_hours = [r.hour for r in hourly_results if r.status == "PEAK"]
    total_passengers = sum(r.predicted_passengers for r in hourly_results)

    return DayForecastResponse(
        target_date=target_date,
        day_of_week=target_dt.strftime("%A"),
        model_version=model_version,
        hourly=hourly_results,
        peak_hours=peak_hours,
        total_predicted_passengers=total_passengers,
    )


def _run_single_step(
    model,
    scaler,
    hour: int,
    day_of_week: int,
    month: int,
    event_impact: int,
) -> PredictDemandResponse:
    """
    Single-step inference for a specific hour/day combination.
    Uses the last 24 hours of dataset as the seed window.
    """
    import pandas as pd

    df = pd.read_csv(_CSV_PATH)
    hourly_rows = []
    for _, row in df.tail(5).iterrows():
        base_date = pd.to_datetime(row["date"])
        import ast
        for h in ast.literal_eval(row["hourly_breakdown"]):
            hourly_rows.append([
                h["passengers"], h["hour"],
                base_date.dayofweek, base_date.month,
                row["event_impact_level"],
            ])

    import numpy as np
    seed = np.array(hourly_rows[-SEQUENCE_LENGTH:], dtype=float)
    batch = scaler.transform(seed).reshape(1, SEQUENCE_LENGTH, N_FEATURES)

    pred_scaled = model.predict(batch, verbose=0)[0, 0]
    dummy = np.zeros((1, N_FEATURES))
    dummy[0, 0] = pred_scaled
    passengers = max(0, int(scaler.inverse_transform(dummy)[0, 0]))

    trains_req, headway, status = compute_headway(passengers)

    return PredictDemandResponse(
        hour=hour,
        predicted_passengers=passengers,
        predicted_headway_minutes=headway,
        trains_required=trains_req,
        status=status,
    )


class Predictor:
    """
    Async-safe wrapper around the synchronous TF inference functions.
    All heavy computation runs in asyncio's default thread pool executor
    so the event loop is never blocked.
    """

    def __init__(self, loader: ModelLoader) -> None:
        self._loader = loader

    def _assert_ready(self) -> None:
        if not self._loader.is_ready():
            raise ServiceUnavailableException(
                "ML model is not available. Ensure model artifacts are present in ml_assets/."
            )

    async def forecast_day(
        self,
        target_date: date,
        event_impact_level: int = 0,
    ) -> DayForecastResponse:
        """Full 24-hour recursive forecast for a target date."""
        self._assert_ready()
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            _run_day_forecast,
            self._loader.get_model(),
            self._loader.get_scaler(),
            self._loader.model_version,
            target_date,
            event_impact_level,
        )

    async def predict_single(
        self,
        hour: int,
        day_of_week: int,
        month: int,
        event_impact: int = 0,
    ) -> PredictDemandResponse:
        """Single-step demand prediction for a specific hour."""
        self._assert_ready()
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            _run_single_step,
            self._loader.get_model(),
            self._loader.get_scaler(),
            hour,
            day_of_week,
            month,
            event_impact,
        )
