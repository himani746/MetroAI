# Database Schema

All tables use PostgreSQL. Timestamps are UTC.

---

## users

| Column | Type | Constraints |
|--------|------|-------------|
| id | SERIAL | PRIMARY KEY |
| name | VARCHAR(100) | NOT NULL |
| email | VARCHAR(255) | NOT NULL, UNIQUE |
| password_hash | VARCHAR(255) | NOT NULL |
| role | VARCHAR(20) | NOT NULL, default `'commuter'` |
| is_active | BOOLEAN | NOT NULL, default `true` |
| created_at | TIMESTAMPTZ | NOT NULL, default `now()` |

`role` ∈ `{ 'commuter', 'operator', 'admin' }`

---

## stations

| Column | Type | Constraints |
|--------|------|-------------|
| id | SERIAL | PRIMARY KEY |
| name | VARCHAR(100) | NOT NULL, UNIQUE |
| latitude | FLOAT | NOT NULL |
| longitude | FLOAT | NOT NULL |
| sequence_order | INTEGER | NOT NULL, UNIQUE |
| is_active | BOOLEAN | NOT NULL, default `true` |
| created_at | TIMESTAMPTZ | NOT NULL, default `now()` |

25 Blue Line stations, `sequence_order` 0 (Aluva) → 24 (Tripunithura Terminal).

---

## trains

| Column | Type | Constraints |
|--------|------|-------------|
| id | SERIAL | PRIMARY KEY |
| train_code | VARCHAR(20) | NOT NULL, UNIQUE |
| current_station_id | INTEGER | FK → stations(id), nullable |
| direction | VARCHAR(20) | NOT NULL |
| occupancy_percent | INTEGER | NOT NULL, default `0`, 0–100 |
| status | VARCHAR(20) | NOT NULL, default `'at_station'` |
| last_updated | TIMESTAMPTZ | nullable |

`direction` ∈ `{ 'aluva', 'tripunithura' }`  
`status` ∈ `{ 'moving', 'at_station', 'out_of_service' }`  
Max fleet size: 25 trains. Default operational simulation starts with 6 trains (`KM-101`, `KM-103`, `KM-105`, `KM-202`, `KM-204`, `KM-206`).

---

## schedules

| Column | Type | Constraints |
|--------|------|-------------|
| id | SERIAL | PRIMARY KEY |
| train_id | INTEGER | NOT NULL, FK → trains(id) |
| station_id | INTEGER | NOT NULL, FK → stations(id) |
| scheduled_arrival | TIMESTAMPTZ | NOT NULL |
| scheduled_departure | TIMESTAMPTZ | NOT NULL |
| actual_arrival | TIMESTAMPTZ | nullable |
| actual_departure | TIMESTAMPTZ | nullable |
| delay_minutes | NUMERIC(5,2) | NOT NULL, default `0.0` |
| created_at | TIMESTAMPTZ | NOT NULL, default `now()` |

---

## predictions

| Column | Type | Constraints |
|--------|------|-------------|
| id | SERIAL | PRIMARY KEY |
| prediction_date | DATE | NOT NULL |
| hour | INTEGER | NOT NULL, 0–23 |
| predicted_passengers | INTEGER | NOT NULL |
| predicted_headway_minutes | INTEGER | NOT NULL |
| event_impact_level | INTEGER | NOT NULL, default `0` |
| model_version | VARCHAR(10) | NOT NULL, default `'v3'` |
| created_at | TIMESTAMPTZ | NOT NULL, default `now()` |

UNIQUE constraint on `(prediction_date, hour)` — upserted on each forecast run.

---

## alerts

| Column | Type | Constraints |
|--------|------|-------------|
| id | SERIAL | PRIMARY KEY |
| type | VARCHAR(30) | NOT NULL |
| severity | VARCHAR(10) | NOT NULL |
| message | TEXT | NOT NULL |
| station_id | INTEGER | FK → stations(id), nullable |
| is_resolved | BOOLEAN | NOT NULL, default `false` |
| resolved_at | TIMESTAMPTZ | nullable |
| created_at | TIMESTAMPTZ | NOT NULL, default `now()` |

`type` ∈ `{ 'peak_load', 'delay', 'service_disruption', 'system' }`  
`severity` ∈ `{ 'info', 'warning', 'critical' }`

---

## passenger_analytics

| Column | Type | Constraints |
|--------|------|-------------|
| id | SERIAL | PRIMARY KEY |
| station_id | INTEGER | NOT NULL, FK → stations(id) |
| recorded_at | TIMESTAMPTZ | NOT NULL |
| passenger_count | INTEGER | NOT NULL |
| direction | VARCHAR(20) | NOT NULL |
| source | VARCHAR(20) | NOT NULL, default `'actual'` |

`direction` ∈ `{ 'aluva', 'tripunithura' }`  
`source` ∈ `{ 'actual', 'predicted' }`  
Composite index on `(station_id, recorded_at)` for time-range queries.
