"""
Generate today's LSTM predictions and insert into the predictions table.
Run from backend/: python seed_predictions.py
"""
import os, ast, math, pickle, asyncio
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import numpy as np
import pandas as pd
from datetime import date
from tensorflow.keras.models import load_model
import asyncpg

# ── Config ────────────────────────────────────────────────────
MODEL_PATH  = "ml_assets/metro_lstm_model_v3.h5"
SCALER_PATH = "ml_assets/scaler_v3.pkl"
CSV_PATH    = "../metro_data_with_events.csv"
DB_DSN      = "postgresql://kochi_metro:metro_secure_2024@localhost:5432/kochi_metro_db"

TRAIN_CAPACITY = 1000
MIN_HEADWAY    = 3
MAX_HEADWAY    = 15

# ── Load model ────────────────────────────────────────────────
print("Loading model...")
model = load_model(MODEL_PATH, compile=False)
with open(SCALER_PATH, 'rb') as f:
    scaler = pickle.load(f)

# ── Build seed window ─────────────────────────────────────────
today = date.today()
target_dt = pd.Timestamp(today)
df = pd.read_csv(CSV_PATH)

rows = []
for _, row in df.tail(5).iterrows():
    base = pd.to_datetime(row['date'])
    for h in ast.literal_eval(row['hourly_breakdown']):
        rows.append([h['passengers'], h['hour'],
                     base.dayofweek, base.month,
                     row['event_impact_level']])

window = scaler.transform(np.array(rows[-24:]))
batch  = window.reshape(1, 24, 5)

# ── Run forecast ──────────────────────────────────────────────
print(f"Forecasting for {today}...")
results = []
for h in range(24):
    pred  = model.predict(batch, verbose=0)[0, 0]
    dummy = np.zeros((1, 5)); dummy[0, 0] = pred
    pax   = max(0, int(scaler.inverse_transform(dummy)[0, 0]))

    if 6 <= h <= 23:
        trains  = math.ceil(pax / TRAIN_CAPACITY)
        raw_hw  = 60 / trains if trains > 0 else MAX_HEADWAY
        hw      = max(MIN_HEADWAY, min(MAX_HEADWAY, round(raw_hw)))
        status  = 'PEAK' if hw <= 5 else ('NORMAL' if hw <= 10 else 'LOW')
        results.append((h, pax, hw, status))
        print(f"  {h:02d}:00 | {pax:6d} pax | {hw:2d} min | {status}")

    next_f = np.array([[pax, h, target_dt.dayofweek, target_dt.month, 0]])
    batch  = np.append(batch[:, 1:, :],
                       scaler.transform(next_f).reshape(1, 1, 5), axis=1)

# ── Insert into DB ────────────────────────────────────────────
async def insert():
    conn = await asyncpg.connect(DB_DSN)
    try:
        # Clear existing predictions for today
        await conn.execute(
            "DELETE FROM predictions WHERE prediction_date = $1", today
        )
        for (h, pax, hw, _status) in results:
            await conn.execute("""
                INSERT INTO predictions
                    (prediction_date, hour, predicted_passengers,
                     predicted_headway_minutes, event_impact_level, model_version)
                VALUES ($1, $2, $3, $4, $5, $6)
            """, today, h, pax, hw, 0, 'v3')
        print(f"\nInserted {len(results)} predictions for {today}")
    finally:
        await conn.close()

asyncio.run(insert())
print("Done.")
