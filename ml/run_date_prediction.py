import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
import pandas as pd
import numpy as np
import pickle, ast, math
from tensorflow.keras.models import load_model

# CONFIGURATION
TRAIN_CAPACITY = 975   # Kochi Metro: ~975 pax/train (seated + standing)
MAX_FLEET = 25         # Total Kochi Metro fleet size
MIN_HEADWAY = 3        # Minimum minutes between trains (Safety/Rolling Stock)
MAX_HEADWAY = 15       # Maximum minutes between trains (Service Level Agreement)

model = load_model("metro_lstm_model_v3.h5", compile=False)
with open('scaler_v3.pkl', 'rb') as f:
    scaler = pickle.load(f)

def predict_date(target_date_str):
    target_dt = pd.to_datetime(target_date_str)
    df = pd.read_csv("ml/metro_data_with_events.csv")
    
    # Get impact level for target date
    event_row = df[df['date'] == target_date_str]
    target_impact = event_row['event_impact_level'].values[0] if not event_row.empty else 0
    
    # Initial Baseline (Last 24 hours from data)
    hourly_rows = []
    for _, row in df.tail(5).iterrows():
        base_date = pd.to_datetime(row['date'])
        h_data = ast.literal_eval(row['hourly_breakdown'])
        for h in h_data:
            hourly_rows.append([h['passengers'], h['hour'], base_date.dayofweek, base_date.month, row['event_impact_level']])
    
    # Issue #1 Fix: Use scaled data directly for recursion
    current_window = scaler.transform(np.array(hourly_rows[-24:]))
    current_batch = current_window.reshape(1, 24, 5)

    print(f"\nAI OPERATIONAL PLAN FOR: {target_dt.strftime('%A, %d %B %Y')}")
    print("="*85)
    print(f"{'TIME':<10} | {'DEMAND':<10} | {'STATUS':<12} | {'TRAINS/HR':<12} | {'HEADWAY (MIN)'}")
    print("-"*85)

    for h in range(24):
        pred_scaled_val = model.predict(current_batch, verbose=0)[0, 0]
        
        # Inverse transform to get actual passenger count
        dummy = np.zeros((1, 5))
        dummy[0, 0] = pred_scaled_val
        actual_demand = int(scaler.inverse_transform(dummy)[0, 0])

        if 6 <= h <= 23:
            # Issue #4 Fix: Capacity-Based Optimization
            # Trains required = Demand / Capacity
            trains_req = math.ceil(actual_demand / TRAIN_CAPACITY)
            trains_req = max(1, min(trains_req, MAX_FLEET))  # cap to actual fleet
            
            # Headway = 60 minutes / number of trains
            if trains_req > 0:
                raw_headway = 60 / trains_req
                # Constrain headway between MIN and MAX limits
                headway = max(MIN_HEADWAY, min(MAX_HEADWAY, round(raw_headway)))
            else:
                headway = MAX_HEADWAY

            status = "PEAK" if headway <= 5 else ("NORMAL" if headway <= 10 else "LOW")
            
            print(f"{h:02d}:00{' ':<5} | {actual_demand:<10} | {status:<12} | {trains_req:<12} | {headway}m")

        # Prepare next batch (Update features for current hour 'h')
        # We re-scale the target features to match the batch format
        next_features = np.array([[actual_demand, h, target_dt.dayofweek, target_dt.month, target_impact]])
        next_features_scaled = scaler.transform(next_features)
        
        # Append and slide
        current_batch = np.append(current_batch[:, 1:, :], next_features_scaled.reshape(1, 1, 5), axis=1)

    print("="*85)

user_date = input("Enter Prediction Date (YYYY-MM-DD): ")
predict_date(user_date)2026