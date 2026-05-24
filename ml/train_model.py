"""
Train the LSTM model and save artifacts to ml_assets/.
Run from the project root: python ml/train_model.py
"""
import os, ast, pickle
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, Input
from tensorflow.keras.callbacks import EarlyStopping

CSV_PATH      = "ml/metro_data_with_events.csv"
MODEL_OUT     = "backend/ml_assets/metro_lstm_model_v3.h5"
SCALER_OUT    = "backend/ml_assets/scaler_v3.pkl"
SEQUENCE_LEN  = 24
FEATURES      = ['passengers', 'hour', 'day_of_week', 'month', 'event_impact']

os.makedirs("backend/ml_assets", exist_ok=True)

# ── 1. Build hourly rows ──────────────────────────────────────
df = pd.read_csv(CSV_PATH)
rows = []
for _, row in df.iterrows():
    base = pd.to_datetime(row['date'])
    for h in ast.literal_eval(row['hourly_breakdown']):
        rows.append([h['passengers'], h['hour'],
                     base.dayofweek, base.month,
                     row['event_impact_level']])

data = np.array(rows, dtype=float)
print(f"Total hourly rows: {len(data)}")

# ── 2. Scale ──────────────────────────────────────────────────
scaler = MinMaxScaler()
scaled = scaler.fit_transform(data)

# ── 3. Sequences ─────────────────────────────────────────────
X, y = [], []
for i in range(len(scaled) - SEQUENCE_LEN):
    X.append(scaled[i:i + SEQUENCE_LEN])
    y.append(scaled[i + SEQUENCE_LEN, 0])
X, y = np.array(X), np.array(y)

split = int(len(X) * 0.8)
X_train, X_test = X[:split], X[split:]
y_train, y_test = y[:split], y[split:]
print(f"Train: {len(X_train)}  Test: {len(X_test)}")

# ── 4. Model ──────────────────────────────────────────────────
model = Sequential([
    Input(shape=(SEQUENCE_LEN, len(FEATURES))),
    LSTM(100, return_sequences=True),
    Dropout(0.2),
    LSTM(50),
    Dropout(0.2),
    Dense(1),
])
model.compile(optimizer='adam', loss='mse')

es = EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True)
print("Training…")
model.fit(X_train, y_train, epochs=20, batch_size=32,
          validation_split=0.1, callbacks=[es], verbose=1)

# ── 5. Evaluate ───────────────────────────────────────────────
y_pred = model.predict(X_test, verbose=0)
dummy_t = np.zeros((len(y_test), len(FEATURES))); dummy_t[:, 0] = y_test
dummy_p = np.zeros((len(y_pred), len(FEATURES))); dummy_p[:, 0] = y_pred[:, 0]
y_test_inv = scaler.inverse_transform(dummy_t)[:, 0]
y_pred_inv = scaler.inverse_transform(dummy_p)[:, 0]
rmse = np.sqrt(np.mean((y_test_inv - y_pred_inv) ** 2))
mae  = np.mean(np.abs(y_test_inv - y_pred_inv))
print(f"\nRMSE: {rmse:.1f} pax   MAE: {mae:.1f} pax")

# ── 6. Save ───────────────────────────────────────────────────
model.save(MODEL_OUT)
with open(SCALER_OUT, 'wb') as f:
    pickle.dump(scaler, f)

print(f"\nSaved model  → {MODEL_OUT}")
print(f"Saved scaler → {SCALER_OUT}")
