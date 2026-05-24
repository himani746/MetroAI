import asyncio
import os
import pickle
from pathlib import Path

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"   # Suppress TF C++ logs

import numpy as np
from sklearn.preprocessing import MinMaxScaler

from app.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()

# Feature order must match train_v2.py exactly
FEATURE_NAMES = ["passengers", "hour", "day_of_week", "month", "event_impact"]
N_FEATURES = len(FEATURE_NAMES)
SEQUENCE_LENGTH = 24


class ModelLoader:
    """
    Singleton that holds the loaded TF model and fitted scaler.
    Call load() once at startup; get_model() / get_scaler() everywhere else.
    """

    _instance: "ModelLoader | None" = None
    _lock: asyncio.Lock = asyncio.Lock()

    def __init__(self) -> None:
        self._model = None
        self._scaler: MinMaxScaler | None = None
        self._model_version: str = "v3"
        self._loaded: bool = False

    @classmethod
    async def get_instance(cls) -> "ModelLoader":
        async with cls._lock:
            if cls._instance is None:
                cls._instance = cls()
            return cls._instance

    async def load(self) -> None:
        """Loads model and scaler from disk. Called once during app startup."""
        if self._loaded:
            return

        model_path = Path(settings.ml_model_path)
        scaler_path = Path(settings.ml_scaler_path)

        if not model_path.exists():
            logger.warning(
                "ML model not found at %s — prediction endpoints will be unavailable",
                model_path,
            )
            return

        if not scaler_path.exists():
            logger.warning(
                "Scaler not found at %s — prediction endpoints will be unavailable",
                scaler_path,
            )
            return

        try:
            # Import here to avoid TF loading at module import time
            from tensorflow.keras.models import load_model as tf_load_model

            logger.info("Loading LSTM model from %s...", model_path)
            self._model = tf_load_model(str(model_path), compile=False)

            with open(scaler_path, "rb") as f:
                self._scaler = pickle.load(f)

            self._loaded = True
            logger.info("ML model and scaler loaded successfully (version=%s)", self._model_version)
        except Exception as e:
            logger.error("Failed to load ML model: %s", e)
            raise

    def is_ready(self) -> bool:
        return self._loaded and self._model is not None and self._scaler is not None

    def get_model(self):
        if not self.is_ready():
            raise RuntimeError("ML model is not loaded. Check ml_assets/ directory.")
        return self._model

    def get_scaler(self) -> MinMaxScaler:
        if not self.is_ready():
            raise RuntimeError("Scaler is not loaded. Check ml_assets/ directory.")
        return self._scaler

    @property
    def model_version(self) -> str:
        return self._model_version

    def inverse_transform_passengers(self, scaled_value: float) -> int:
        """
        Inverse-transforms a single scaled passenger prediction back to raw count.
        Mirrors the dummy-padding technique from run_date_prediction.py.
        """
        dummy = np.zeros((1, N_FEATURES))
        dummy[0, 0] = scaled_value
        return max(0, int(self._scaler.inverse_transform(dummy)[0, 0]))
