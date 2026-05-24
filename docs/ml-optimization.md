# ML & Headway Optimization

## Model

| Property | Value |
|----------|-------|
| Architecture | LSTM (TensorFlow) |
| Artifact | `ml_assets/metro_lstm_model_v3.h5` |
| Scaler | `ml_assets/scaler_v3.pkl` |
| Input features | `[passengers, hour, day_of_week, month, event_impact_level]` |
| Sequence length | 24 hours (recursive forecast) |
| Version | v3 |

---

## Headway Optimizer

### Fleet Constants

| Parameter | Value | Notes |
|-----------|-------|-------|
| `ML_TRAIN_CAPACITY` | 975 | Seated + standing per Kochi Metro train |
| `ML_MAX_FLEET` | 25 | Maximum Kochi Metro fleet size (hard cap) |
| `ML_MIN_HEADWAY` | 3 min | Safety / rolling stock minimum |
| `ML_MAX_HEADWAY` | 15 min | Service level agreement maximum |

> The simulation starts with **6 trains** by default. The admin can scale this up to 25 via `POST /admin/approve-headway` (`trains_required` field), which writes the target count to Redis key `system:active_train_count`.

### Formula

```
trains_required = clamp(ceil(passengers / capacity), 1, MAX_FLEET)
raw_headway     = 60 / trains_required
headway         = clamp(raw_headway, MIN_HEADWAY, MAX_HEADWAY)
```

### Status Labels

| Status | Headway Range | Meaning |
|--------|---------------|---------|
| `PEAK` | 3–5 min | Maximum frequency, high demand |
| `NORMAL` | 6–10 min | Standard operations |
| `LOW` | 11–15 min | Reduced frequency, low demand |

### Reference Calculations

| Scenario | Passengers | Trains | Headway | Status |
|----------|-----------|--------|---------|--------|
| Peak today | 13,547 | 14 | 4 min | PEAK |
| Morning shoulder | 8,500 | 9 | 7 min | NORMAL |
| Early morning | 1,500 | 2 | 15 min | LOW |
| Fleet ceiling hit | 25,000+ | 25 (capped) | 3 min | PEAK |

---

## Inference Endpoints

| Endpoint | Description |
|----------|-------------|
| `POST /ml/forecast` | Full 24-hour recursive LSTM forecast, cached 55 min |
| `POST /ml/predict-demand` | Single-step inference for a specific hour |
| `POST /ml/optimize-headway` | Pure headway calculation, no ML inference |

---

## Event Impact Levels

| Level | Description |
|-------|-------------|
| 0 | No event (auto-detect from dataset) |
| 1 | Minor (exam season, small gathering) |
| 2 | Moderate (city event, festival) |
| 3 | Major festival |
| 4 | Very high impact |
| 5 | Exceptional (Onam, Thiruvonam) |

---

## Runtime CSV Dependency

The LSTM predictor (`app/ml/predictor.py`) reads `metro_data_with_events.csv` at inference time to build the seed window for recursive forecasting. The file must be present at the path `metro_data_with_events.csv` **relative to the working directory** when the backend process starts.

In Docker, the working directory is `/app`, so the file must be present at `/app/metro_data_with_events.csv`. Ensure it is copied into the image or mounted as a volume.

---

## Caching Strategy

- Forecast results cached in Redis with a **55-minute TTL**
- TTL is set to expire just before the next hourly Celery job runs
- Cache key pattern: `forecast:{YYYY-MM-DD}`
- Subsequent calls for the same date return instantly from cache
