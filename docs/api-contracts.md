# Kochi Metro Intelligence — API Contracts v2.0
# STATUS: FROZEN FOR FRONTEND INTEGRATION
# Last Updated: 2025
# Base URL: /api/v1

---

## GLOBAL CONVENTIONS

### Request Headers
```
Content-Type: application/json
Authorization: Bearer <access_token>   (required on protected routes)
```

### All Timestamps
ISO 8601 UTC format: `"2025-01-15T08:30:00Z"`

### All Dates
ISO 8601 date format: `"2025-01-15"`

---

## ERROR RESPONSE FORMAT

All errors return this exact envelope. No exceptions.

```json
{
  "success": false,
  "error": "<string or array>"
}
```

### Validation Error (422)
```json
{
  "success": false,
  "error": [
    { "field": "body.email", "message": "value is not a valid email address" },
    { "field": "body.password", "message": "String should have at least 8 characters" }
  ]
}
```

### HTTP Status Codes Used
| Code | Meaning |
|------|---------|
| 200 | OK |
| 201 | Created |
| 204 | No Content (no body) |
| 400 | Bad Request |
| 401 | Unauthorized — missing or invalid token |
| 403 | Forbidden — valid token, insufficient role |
| 404 | Not Found |
| 409 | Conflict — duplicate resource |
| 422 | Validation Error |
| 503 | Service Unavailable — ML model not loaded |

---

## ROLE PERMISSIONS

| Role | Level | Description |
|------|-------|-------------|
| `commuter` | 1 | Public user. Read-only access to public endpoints. |
| `operator` | 2 | Metro staff. Access to predictions, schedules, analytics. |
| `admin` | 3 | Full access including writes, seeds, and admin controls. |

### Permission Matrix
| Endpoint Group | commuter | operator | admin |
|----------------|----------|----------|-------|
| Health | ✅ | ✅ | ✅ |
| Auth (login/register) | ✅ | ✅ | ✅ |
| Auth (me) | ✅ | ✅ | ✅ |
| Stations (read) | ✅ | ✅ | ✅ |
| Stations (write) | ❌ | ❌ | ✅ |
| Trains (live read) | ✅ | ✅ | ✅ |
| Trains (write) | ❌ | ❌ | ✅ |
| Schedules (read) | ✅ | ✅ | ✅ |
| Schedules (write) | ❌ | ✅ | ✅ |
| Predictions | ❌ | ✅ | ✅ |
| ML Inference | ❌ | ✅ | ✅ |
| Alerts (read) | ✅ | ✅ | ✅ |
| Alerts (write/resolve) | ❌ | ✅ | ✅ |
| Journey Planner | ✅ | ✅ | ✅ |
| Admin Controls | ❌ | ❌ | ✅ |

---

## AUTHENTICATION

### Token Lifecycle
```
POST /auth/login
  → access_token  (30 min expiry, sent in response body)
  → refresh_token (7 day expiry, set as httpOnly cookie)

Store access_token in memory (NOT localStorage).
Send as: Authorization: Bearer <access_token>

When access_token expires (401 received):
  → POST /auth/refresh with refresh_token in body
  → receive new access_token

POST /auth/logout
  → clears refresh_token cookie
  → discard access_token from memory
```

### JWT Payload (decoded)
```json
{
  "sub": "42",
  "role": "admin",
  "type": "access",
  "exp": 1705312200,
  "iat": 1705310400
}
```

---

### POST /auth/register
Creates a new commuter account. Role defaults to `commuter`.

**Auth:** None

**Request**
```json
{
  "name": "Arjun Nair",
  "email": "arjun@example.com",
  "password": "securepass123"
}
```

| Field | Type | Rules |
|-------|------|-------|
| name | string | min 2, max 100 chars |
| email | string | valid email format |
| password | string | min 8, max 128 chars |
| role | string | optional, default `"commuter"` |

**Response 201**
```json
{
  "id": 42,
  "name": "Arjun Nair",
  "email": "arjun@example.com",
  "role": "commuter",
  "is_active": true,
  "created_at": "2025-01-15T08:30:00Z"
}
```

**Errors**
| Status | Condition |
|--------|-----------|
| 409 | Email already registered |
| 422 | Validation failure |

---

### POST /auth/login
Authenticates a user and returns tokens.

**Auth:** None

**Request**
```json
{
  "email": "arjun@example.com",
  "password": "securepass123"
}
```

**Response 200**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "role": "admin",
  "user_id": 42,
  "name": "Arjun Nair"
}
```

Sets `refresh_token` as `httpOnly; Secure; SameSite=Lax` cookie scoped to `/api/v1/auth/refresh`.

**Errors**
| Status | Condition |
|--------|-----------|
| 401 | Invalid email or password |
| 401 | Account is disabled |

---

### POST /auth/refresh
Issues a new access token using the refresh token.

**Auth:** None (refresh token sent in body)

**Request**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response 200**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Errors**
| Status | Condition |
|--------|-----------|
| 401 | Invalid or expired refresh token |

---

### POST /auth/logout
Clears the refresh token cookie.

**Auth:** None

**Response 204** — No body.

---

### GET /auth/me
Returns the currently authenticated user's profile.

**Auth:** Any authenticated user

**Response 200**
```json
{
  "id": 42,
  "name": "Arjun Nair",
  "email": "arjun@example.com",
  "role": "admin",
  "is_active": true,
  "created_at": "2025-01-15T08:30:00Z"
}
```

**Errors**
| Status | Condition |
|--------|-----------|
| 401 | Missing or invalid token |

---

## STATIONS

### GET /stations
Returns all stations ordered by `sequence_order` (Aluva=0 → Tripunithura Terminal=24).

**Auth:** None

**Query Parameters**
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| active_only | boolean | true | Filter to active stations only |

**Response 200**
```json
[
  {
    "id": 1,
    "name": "Aluva",
    "latitude": 10.1004,
    "longitude": 76.3519,
    "sequence_order": 0,
    "is_active": true,
    "created_at": "2025-01-15T08:30:00Z"
  },
  {
    "id": 2,
    "name": "Pulinchodu",
    "latitude": 10.0889,
    "longitude": 76.3499,
    "sequence_order": 1,
    "is_active": true,
    "created_at": "2025-01-15T08:30:00Z"
  }
]
```

---

### GET /stations/{station_id}
Returns a single station by ID.

**Auth:** None

**Path Parameters**
| Param | Type | Description |
|-------|------|-------------|
| station_id | integer | Station database ID |

**Response 200**
```json
{
  "id": 9,
  "name": "Edapally",
  "latitude": 10.0250,
  "longitude": 76.3080,
  "sequence_order": 8,
  "is_active": true,
  "created_at": "2025-01-15T08:30:00Z"
}
```

**Errors**
| Status | Condition |
|--------|-----------|
| 404 | Station not found |

---

### POST /stations
Creates a new station.

**Auth:** Admin only

**Request**
```json
{
  "name": "New Station",
  "latitude": 10.0500,
  "longitude": 76.3100,
  "sequence_order": 25
}
```

| Field | Type | Rules |
|-------|------|-------|
| name | string | min 2, max 100 chars, unique |
| latitude | float | -90.0 to 90.0 |
| longitude | float | -180.0 to 180.0 |
| sequence_order | integer | >= 0, unique |

**Response 201** — Same as StationResponse above.

**Errors**
| Status | Condition |
|--------|-----------|
| 409 | Station name already exists |
| 403 | Not admin |

---

### PATCH /stations/{station_id}
Partially updates a station. All fields optional.

**Auth:** Admin only

**Request**
```json
{
  "name": "Updated Name",
  "is_active": false
}
```

| Field | Type | Rules |
|-------|------|-------|
| name | string | optional, min 2, max 100 |
| latitude | float | optional |
| longitude | float | optional |
| is_active | boolean | optional |

**Response 200** — Same as StationResponse.

**Errors**
| Status | Condition |
|--------|-----------|
| 404 | Station not found |
| 403 | Not admin |

---

### DELETE /stations/{station_id}
Deletes a station.

**Auth:** Admin only

**Response 204** — No body.

**Errors**
| Status | Condition |
|--------|-----------|
| 404 | Station not found |
| 403 | Not admin |

---

### POST /stations/seed
Idempotent seed — inserts all 25 Blue Line stations. Safe to call multiple times.

**Auth:** Admin only

**Response 200**
```json
{
  "created": 25,
  "skipped": 0,
  "total": 25
}
```

---

## TRAINS

### GET /trains/live
Returns all in-service trains with current station and occupancy. Used by the live map.

**Auth:** None

**Response 200**
```json
[
  {
    "train_id": "KM-101",
    "station": "Aluva",
    "direction": "tripunithura",
    "occupancy": 45,
    "status": "at_station"
  },
  {
    "train_id": "KM-103",
    "station": "Edapally",
    "direction": "tripunithura",
    "occupancy": 62,
    "status": "moving"
  },
  {
    "train_id": "KM-202",
    "station": "Tripunithura Terminal",
    "direction": "aluva",
    "occupancy": 55,
    "status": "at_station"
  }
]
```

### LiveTrainResponse Fields
| Field | Type | Values |
|-------|------|--------|
| train_id | string | Train code e.g. `"KM-101"` |
| station | string or null | Current station name, null if between stations |
| direction | string | `"aluva"` or `"tripunithura"` |
| occupancy | integer | 0–100 (percentage) |
| status | string | `"moving"`, `"at_station"`, `"out_of_service"` |

---

### GET /trains/{train_id}
Returns full train record by database ID.

**Auth:** None

**Response 200**
```json
{
  "id": 1,
  "train_code": "KM-101",
  "current_station_id": 1,
  "direction": "tripunithura",
  "occupancy_percent": 45,
  "status": "at_station",
  "last_updated": "2025-01-15T08:30:00Z"
}
```

**Errors**
| Status | Condition |
|--------|-----------|
| 404 | Train not found |

---

### POST /trains
Creates a new train record.

**Auth:** Admin only

**Request**
```json
{
  "train_code": "KM-301",
  "current_station_id": 1,
  "direction": "tripunithura",
  "occupancy_percent": 0,
  "status": "at_station"
}
```

| Field | Type | Rules |
|-------|------|-------|
| train_code | string | min 2, max 20 chars, unique |
| current_station_id | integer or null | optional, FK to stations |
| direction | string | `"aluva"` or `"tripunithura"` |
| occupancy_percent | integer | 0–100, default 0 |
| status | string | `"moving"`, `"at_station"`, `"out_of_service"` |

**Response 201** — Same as TrainResponse above.

**Errors**
| Status | Condition |
|--------|-----------|
| 409 | Train code already exists |
| 403 | Not admin |

---

### PATCH /trains/{train_id}
Partially updates a train. All fields optional.

**Auth:** Admin only

**Request**
```json
{
  "current_station_id": 9,
  "occupancy_percent": 78,
  "status": "moving"
}
```

**Response 200** — Same as TrainResponse.

**Errors**
| Status | Condition |
|--------|-----------|
| 404 | Train not found |
| 403 | Not admin |

---

### POST /trains/seed
Idempotent seed — inserts the 6 initial Blue Line trains.

**Auth:** Admin only

**Response 200**
```json
{
  "created": 6,
  "skipped": 0,
  "total": 6
}
```

---

## JOURNEY PLANNER

> **Note:** Journey planner endpoints are implemented in Phase 4.
> The contracts below are frozen and stable for frontend integration.

### POST /journey/plan
Calculates journey details between two stations.

**Auth:** None

**Request**
```json
{
  "from_station": "Aluva",
  "to_station": "Vyttila"
}
```

| Field | Type | Rules |
|-------|------|-------|
| from_station | string | Must match an existing station name exactly |
| to_station | string | Must match an existing station name exactly, must differ from from_station |

**Response 200**
```json
{
  "from_station": "Aluva",
  "to_station": "Vyttila",
  "stops": 19,
  "duration_minutes": 57,
  "fare_inr": 50,
  "intermediate_stations": [
    "Pulinchodu",
    "Companypady",
    "Ambattukavu",
    "Muttom",
    "Kalamassery",
    "Cochin University",
    "Pathadipalam",
    "Edapally",
    "Changampuzha Park",
    "Palarivattom",
    "JLN Stadium",
    "Kaloor",
    "Town Hall",
    "M.G Road",
    "Maharaja's College",
    "Ernakulam South",
    "Kadavanthra",
    "Elamkulam"
  ],
  "direction": "tripunithura"
}
```

### Fare Table (derived from stop count)
| Stops | Fare (₹) |
|-------|----------|
| 1–2 | 10 |
| 3–5 | 20 |
| 6–8 | 30 |
| 9–12 | 40 |
| 13–17 | 50 |
| 18+ | 60 |

**Errors**
| Status | Condition |
|--------|-----------|
| 404 | Station name not found |
| 400 | from_station and to_station are the same |

---

### GET /journey/eta
Returns ETA for the next train at a given station heading in a given direction.

**Auth:** None

**Query Parameters**
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| station | string | Yes | Station name |
| direction | string | Yes | `"aluva"` or `"tripunithura"` |

**Response 200**
```json
{
  "station": "Edapally",
  "direction": "tripunithura",
  "next_train_id": "KM-103",
  "eta_minutes": 4,
  "current_train_station": "Kalamassery"
}
```

**Errors**
| Status | Condition |
|--------|-----------|
| 404 | Station not found |
| 404 | No trains currently running in that direction |

---

## SCHEDULES

### GET /schedules/train/{train_id}
Returns all scheduled stops for a train, ordered by arrival time.

**Auth:** None

**Path Parameters**
| Param | Type | Description |
|-------|------|-------------|
| train_id | integer | Train database ID |

**Query Parameters**
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| from_time | datetime | null | ISO 8601. Only return schedules at or after this time. |

**Response 200**
```json
[
  {
    "id": 101,
    "train_id": 1,
    "station_id": 1,
    "scheduled_arrival": "2025-01-15T06:00:00Z",
    "scheduled_departure": "2025-01-15T06:02:00Z",
    "actual_arrival": "2025-01-15T06:00:30Z",
    "actual_departure": null,
    "delay_minutes": 0.5,
    "created_at": "2025-01-15T05:00:00Z"
  }
]
```

**Errors**
| Status | Condition |
|--------|-----------|
| 404 | Train not found |

---

### GET /schedules/station/{station_id}
Returns all scheduled arrivals at a station, ordered by arrival time.

**Auth:** None

**Path Parameters**
| Param | Type | Description |
|-------|------|-------------|
| station_id | integer | Station database ID |

**Query Parameters**
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| from_time | datetime | null | ISO 8601. Only return schedules at or after this time. |

**Response 200** — Same as ScheduleResponse array above.

**Errors**
| Status | Condition |
|--------|-----------|
| 404 | Station not found |

---

### GET /schedules/{schedule_id}
Returns a single schedule entry.

**Auth:** None

**Response 200** — Single ScheduleResponse object.

**Errors**
| Status | Condition |
|--------|-----------|
| 404 | Schedule not found |

---

### POST /schedules
Creates a new schedule entry.

**Auth:** Operator or Admin

**Request**
```json
{
  "train_id": 1,
  "station_id": 9,
  "scheduled_arrival": "2025-01-15T08:30:00Z",
  "scheduled_departure": "2025-01-15T08:32:00Z"
}
```

| Field | Type | Rules |
|-------|------|-------|
| train_id | integer | Must exist |
| station_id | integer | Must exist |
| scheduled_arrival | datetime | ISO 8601 UTC |
| scheduled_departure | datetime | ISO 8601 UTC, must be after scheduled_arrival |

**Response 201** — ScheduleResponse object.

**Errors**
| Status | Condition |
|--------|-----------|
| 400 | scheduled_departure is before or equal to scheduled_arrival |
| 404 | Train or station not found |
| 403 | Insufficient role |

---

### PATCH /schedules/{schedule_id}
Updates actual arrival/departure times and delay.

**Auth:** Operator or Admin

**Request**
```json
{
  "actual_arrival": "2025-01-15T08:31:30Z",
  "actual_departure": "2025-01-15T08:33:00Z",
  "delay_minutes": 1.5
}
```

All fields optional. If `actual_arrival` is provided and `delay_minutes` is omitted, delay is auto-calculated from `scheduled_arrival`.

**Response 200** — ScheduleResponse object.

**Errors**
| Status | Condition |
|--------|-----------|
| 404 | Schedule not found |
| 403 | Insufficient role |

---

### DELETE /schedules/{schedule_id}
Deletes a schedule entry.

**Auth:** Operator or Admin

**Response 204** — No body.

**Errors**
| Status | Condition |
|--------|-----------|
| 404 | Schedule not found |
| 403 | Insufficient role |

---

## PREDICTIONS

### GET /predictions/hourly
Returns persisted hourly LSTM predictions for a date from the database.
Run `POST /ml/forecast` first to generate predictions for a date.

**Auth:** Operator or Admin

**Query Parameters**
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| prediction_date | date | today | ISO 8601 date e.g. `2025-01-15` |

**Response 200**
```json
[
  {
    "id": 1,
    "prediction_date": "2025-01-15",
    "hour": 6,
    "predicted_passengers": 1594,
    "predicted_headway_minutes": 15,
    "event_impact_level": 0,
    "model_version": "v3",
    "created_at": "2025-01-15T05:00:00Z"
  },
  {
    "id": 2,
    "prediction_date": "2025-01-15",
    "hour": 7,
    "predicted_passengers": 3987,
    "predicted_headway_minutes": 15,
    "event_impact_level": 0,
    "model_version": "v3",
    "created_at": "2025-01-15T05:00:00Z"
  },
  {
    "id": 3,
    "prediction_date": "2025-01-15",
    "hour": 8,
    "predicted_passengers": 10366,
    "predicted_headway_minutes": 6,
    "event_impact_level": 0,
    "model_version": "v3",
    "created_at": "2025-01-15T05:00:00Z"
  }
]
```

### PredictionResponse Fields
| Field | Type | Description |
|-------|------|-------------|
| id | integer | Database ID |
| prediction_date | date | Date this prediction is for |
| hour | integer | Hour of day (6–23, operational hours only) |
| predicted_passengers | integer | Predicted passenger count for that hour |
| predicted_headway_minutes | integer | Optimal train frequency in minutes |
| event_impact_level | integer | 0 = no event, 1–5 = increasing event impact |
| model_version | string | ML model artifact version e.g. `"v3"` |
| created_at | datetime | When this prediction was generated |

**Errors**
| Status | Condition |
|--------|-----------|
| 404 | No predictions found for that date. Run POST /ml/forecast first. |
| 403 | Insufficient role |

---

## ML INFERENCE

### POST /ml/forecast
Runs the full 24-hour recursive LSTM forecast for a target date.
Results are cached in Redis (55 min TTL) and persisted to the predictions table.
Subsequent calls for the same date return the cached result instantly.

**Auth:** Operator or Admin

**Request**
```json
{
  "target_date": "2025-01-15",
  "event_impact_level": 0
}
```

| Field | Type | Rules |
|-------|------|-------|
| target_date | date | ISO 8601 date |
| event_impact_level | integer | 0–5, default 0. 0 = auto-detect from dataset. |

**Response 200**
```json
{
  "target_date": "2025-01-15",
  "day_of_week": "Wednesday",
  "model_version": "v3",
  "hourly": [
    {
      "hour": 6,
      "predicted_passengers": 1594,
      "predicted_headway_minutes": 15,
      "trains_required": 1,
      "status": "LOW",
      "event_impact_level": 0
    },
    {
      "hour": 8,
      "predicted_passengers": 10366,
      "predicted_headway_minutes": 6,
      "trains_required": 11,
      "status": "PEAK",
      "event_impact_level": 0
    },
    {
      "hour": 18,
      "predicted_passengers": 11163,
      "predicted_headway_minutes": 6,
      "trains_required": 12,
      "status": "PEAK",
      "event_impact_level": 0
    }
  ],
  "peak_hours": [8, 9, 10, 17, 18, 19],
  "total_predicted_passengers": 79742
}
```

### HourlyPrediction Fields
| Field | Type | Description |
|-------|------|-------------|
| hour | integer | Hour of day (6–23) |
| predicted_passengers | integer | Predicted passenger count |
| predicted_headway_minutes | integer | Optimal headway in minutes |
| trains_required | integer | Number of trains needed per hour |
| status | string | `"PEAK"` (≤5 min), `"NORMAL"` (6–10 min), `"LOW"` (>10 min) |
| event_impact_level | integer | Event impact applied to this prediction |

**Errors**
| Status | Condition |
|--------|-----------|
| 503 | ML model not loaded — check ml_assets/ |
| 403 | Insufficient role |

---

### POST /ml/predict-demand
Single-step LSTM inference for a specific hour/day/month combination.
Not cached. Use for real-time queries.

**Auth:** Operator or Admin

**Request**
```json
{
  "hour": 8,
  "day_of_week": 0,
  "month": 1,
  "event_impact_level": 0
}
```

| Field | Type | Rules |
|-------|------|-------|
| hour | integer | 0–23 |
| day_of_week | integer | 0=Monday, 6=Sunday |
| month | integer | 1–12 |
| event_impact_level | integer | 0–5, default 0 |

**Response 200**
```json
{
  "hour": 8,
  "predicted_passengers": 10366,
  "predicted_headway_minutes": 6,
  "trains_required": 11,
  "status": "PEAK"
}
```

**Errors**
| Status | Condition |
|--------|-----------|
| 503 | ML model not loaded |
| 403 | Insufficient role |

---

### POST /ml/optimize-headway
Pure headway calculation. No ML inference. No database.
Formula: `headway = clamp(60 / ceil(passengers / capacity), MIN=3, MAX=15)`

**Auth:** Operator or Admin

**Request**
```json
{
  "predicted_passengers": 11000,
  "train_capacity": 1000
}
```

| Field | Type | Rules |
|-------|------|-------|
| predicted_passengers | integer | >= 0 |
| train_capacity | integer or null | optional, defaults to 1000 |

**Response 200**
```json
{
  "predicted_passengers": 11000,
  "trains_required": 11,
  "headway_minutes": 6,
  "status": "PEAK",
  "train_capacity_used": 1000
}
```

**Errors**
| Status | Condition |
|--------|-----------|
| 403 | Insufficient role |

---

## ALERTS

> **Note:** Alerts endpoints are implemented in Phase 4.
> The contracts below are frozen and stable for frontend integration.

### GET /alerts
Returns all alerts, optionally filtered.

**Auth:** None (public read)

**Query Parameters**
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| is_resolved | boolean | false | Filter by resolution status |
| severity | string | null | `"info"`, `"warning"`, `"critical"` |
| type | string | null | `"peak_load"`, `"delay"`, `"service_disruption"`, `"system"` |
| limit | integer | 50 | Max results |

**Response 200**
```json
[
  {
    "id": 1,
    "type": "peak_load",
    "severity": "warning",
    "message": "High passenger demand predicted at Edapally between 08:00–10:00.",
    "station_id": 9,
    "station_name": "Edapally",
    "is_resolved": false,
    "resolved_at": null,
    "created_at": "2025-01-15T07:45:00Z"
  }
]
```

### AlertResponse Fields
| Field | Type | Values |
|-------|------|--------|
| id | integer | — |
| type | string | `"peak_load"`, `"delay"`, `"service_disruption"`, `"system"` |
| severity | string | `"info"`, `"warning"`, `"critical"` |
| message | string | Human-readable alert message |
| station_id | integer or null | Associated station, null for system-wide alerts |
| station_name | string or null | Station name for display |
| is_resolved | boolean | — |
| resolved_at | datetime or null | — |
| created_at | datetime | — |

---

### GET /alerts/{alert_id}
Returns a single alert.

**Auth:** None

**Response 200** — Single AlertResponse object.

**Errors**
| Status | Condition |
|--------|-----------|
| 404 | Alert not found |

---

### POST /alerts
Creates a new alert.

**Auth:** Operator or Admin

**Request**
```json
{
  "type": "delay",
  "severity": "warning",
  "message": "KM-103 delayed by 8 minutes due to signal fault at Kaloor.",
  "station_id": 12
}
```

| Field | Type | Rules |
|-------|------|-------|
| type | string | `"peak_load"`, `"delay"`, `"service_disruption"`, `"system"` |
| severity | string | `"info"`, `"warning"`, `"critical"` |
| message | string | Required |
| station_id | integer or null | Optional |

**Response 201** — AlertResponse object.

---

### PATCH /alerts/{alert_id}/resolve
Marks an alert as resolved.

**Auth:** Operator or Admin

**Response 200**
```json
{
  "id": 1,
  "type": "peak_load",
  "severity": "warning",
  "message": "High passenger demand predicted at Edapally between 08:00–10:00.",
  "station_id": 9,
  "station_name": "Edapally",
  "is_resolved": true,
  "resolved_at": "2025-01-15T10:15:00Z",
  "created_at": "2025-01-15T07:45:00Z"
}
```

**Errors**
| Status | Condition |
|--------|-----------|
| 404 | Alert not found |
| 403 | Insufficient role |

---

## ADMIN CONTROLS

> **Note:** Admin control endpoints are implemented in Phase 4.
> The contracts below are frozen and stable for frontend integration.

### POST /admin/approve-headway
Applies an AI-recommended headway to the live system. Also sets the active train count in the simulation.

**Auth:** Admin only

**Request**
```json
{
  "headway_minutes": 5,
  "trains_required": 12,
  "reason": "AI recommendation approved for evening peak"
}
```

| Field | Type | Rules |
|-------|------|-------|
| headway_minutes | integer | 3–15 |
| trains_required | integer | 1–50, default 6 |
| reason | string | optional, audit log entry |

**Response 200**
```json
{
  "success": true,
  "headway_minutes": 5,
  "trains_required": 12,
  "applied_at": "2025-01-15T17:00:00Z",
  "applied_by": "Arjun Nair"
}
```

---

### POST /admin/reject-headway
Rejects the current AI headway recommendation and broadcasts a rejection event to the admin dashboard channel.

**Auth:** Admin only

**Request** — No body required.

**Response 200**
```json
{
  "success": true,
  "rejected_by": "Arjun Nair"
}
```

---

### POST /admin/trigger-forecast
Manually triggers the daily LSTM forecast Celery job for a specific date.

**Auth:** Admin only

**Request**
```json
{
  "target_date": "2025-01-15",
  "event_impact_level": 2
}
```

**Response 200**
```json
{
  "success": true,
  "task_id": "celery-task-uuid-here",
  "target_date": "2025-01-15",
  "message": "Forecast job queued successfully"
}
```

---

### GET /admin/system-status
Returns current system health, ML model status, and active train count.

**Auth:** Admin only

**Response 200**
```json
{
  "api": "ok",
  "database": "ok",
  "redis": "ok",
  "ml_model": "loaded",
  "ml_model_version": "v3",
  "active_trains": 6,
  "active_alerts": 2,
  "last_forecast_at": "2025-01-15T05:00:00Z",
  "timestamp": "2025-01-15T08:30:00Z"
}
```

---

## HEALTH

### GET /health
Liveness probe. Confirms the process is running.

**Auth:** None

**Response 200**
```json
{
  "status": "ok",
  "app": "Kochi Metro Intelligence",
  "version": "2.0.0",
  "timestamp": "2025-01-15T08:30:00Z"
}
```

---

### GET /health/ready
Readiness probe. Confirms database and Redis are reachable.

**Auth:** None

**Response 200**
```json
{
  "status": "ready",
  "checks": {
    "database": "ok",
    "redis": "ok"
  },
  "timestamp": "2025-01-15T08:30:00Z"
}
```

**Response 503** (when any dependency is down)
```json
{
  "status": "degraded",
  "checks": {
    "database": "ok",
    "redis": "error: Connection refused"
  },
  "timestamp": "2025-01-15T08:30:00Z"
}
```

---

## WEBSOCKET CHANNELS

### Connection
```
ws://host/ws/{channel}?token=<access_token>
```

JWT is validated on handshake. Invalid or missing token closes the connection with code 4001.

### Available Channels
| Channel | Auth | Description |
|---------|------|-------------|
| `/ws/live-trains` | None | Live train positions, broadcast every 500ms |
| `/ws/alerts` | None | Real-time alert events |
| `/ws/dashboard` | Admin only | Admin dashboard events — headway approvals, forecast completions |

---

### Channel: /ws/live-trains

Receives a full snapshot of all in-service trains every 500ms.
No message needs to be sent by the client — server pushes continuously.

**Incoming message (server → client)**
```json
{
  "event": "train_positions",
  "timestamp": "2025-01-15T08:30:00.500Z",
  "data": [
    {
      "train_id": "KM-101",
      "station": "Aluva",
      "direction": "tripunithura",
      "occupancy": 45,
      "status": "at_station",
      "progress": 0
    },
    {
      "train_id": "KM-103",
      "station": "Edapally",
      "direction": "tripunithura",
      "occupancy": 62,
      "status": "moving",
      "progress": 47
    },
    {
      "train_id": "KM-202",
      "station": "Tripunithura Terminal",
      "direction": "aluva",
      "occupancy": 55,
      "status": "at_station",
      "progress": 0
    }
  ]
}
```

### train_positions Payload Fields
| Field | Type | Description |
|-------|------|-------------|
| event | string | Always `"train_positions"` |
| timestamp | datetime | Server UTC timestamp of this snapshot |
| data | array | Array of train position objects |
| data[].train_id | string | Train code e.g. `"KM-101"` |
| data[].station | string or null | Current or last station name |
| data[].direction | string | `"aluva"` or `"tripunithura"` |
| data[].occupancy | integer | 0–100 percentage |
| data[].status | string | `"moving"`, `"at_station"`, `"out_of_service"` |
| data[].progress | integer | 0–100, percentage progress to next station. 0 when at_station. |

---

### Channel: /ws/alerts

Receives new alert events in real time as they are created or resolved.

**Incoming message — new alert (server → client)**
```json
{
  "event": "alert_created",
  "timestamp": "2025-01-15T08:45:00Z",
  "data": {
    "id": 5,
    "type": "peak_load",
    "severity": "critical",
    "message": "Passenger load exceeding capacity at Edapally. Immediate frequency increase recommended.",
    "station_id": 9,
    "station_name": "Edapally",
    "is_resolved": false,
    "created_at": "2025-01-15T08:45:00Z"
  }
}
```

**Incoming message — alert resolved (server → client)**
```json
{
  "event": "alert_resolved",
  "timestamp": "2025-01-15T09:10:00Z",
  "data": {
    "id": 5,
    "is_resolved": true,
    "resolved_at": "2025-01-15T09:10:00Z"
  }
}
```

### Alert Event Types
| event | Trigger |
|-------|---------|
| `alert_created` | New alert inserted |
| `alert_resolved` | Alert marked resolved |

---

### Channel: /ws/dashboard

Admin-only channel. Receives system-level events for the control panel.

**Incoming message — forecast completed (server → client)**
```json
{
  "event": "forecast_completed",
  "timestamp": "2025-01-15T05:00:00Z",
  "data": {
    "target_date": "2025-01-15",
    "model_version": "v3",
    "peak_hours": [8, 9, 10, 17, 18, 19],
    "total_predicted_passengers": 79742,
    "recommended_headway": 5
  }
}
```

**Incoming message — headway approved (server → client)**
```json
{
  "event": "headway_approved",
  "timestamp": "2025-01-15T17:00:00Z",
  "data": {
    "headway_minutes": 5,
    "applied_by": "Arjun Nair",
    "applied_at": "2025-01-15T17:00:00Z"
  }
}
```

**Incoming message — headway rejected (server → client)**
```json
{
  "event": "headway_rejected",
  "timestamp": "2025-01-15T17:01:00Z",
  "data": {
    "rejected_by": "Arjun Nair",
    "rejected_at": "2025-01-15T17:01:00Z"
  }
}
```

### Dashboard Event Types
| event | Trigger |
|-------|---------|
| `forecast_completed` | Celery forecast job finishes |
| `headway_approved` | Admin approves AI headway recommendation |
| `headway_rejected` | Admin rejects and re-evaluates |
| `system_alert` | Critical system-level event |

---

### WebSocket Connection Lifecycle

```
Client                          Server
  |                               |
  |-- WS Upgrade Request -------> |
  |   ?token=<access_token>       |
  |                               |-- Validate JWT
  |                               |-- Check role (dashboard channel)
  |<-- 101 Switching Protocols -- |
  |                               |
  |<-- {"event": "connected"} --- |   (confirmation frame)
  |                               |
  |<-- {"event": "..."} --------- |   (continuous push)
  |<-- {"event": "..."} --------- |
  |                               |
  |-- Close Frame --------------> |
  |<-- Close Frame -------------- |
```

**Connection confirmation frame**
```json
{
  "event": "connected",
  "channel": "live-trains",
  "timestamp": "2025-01-15T08:30:00Z"
}
```

**Connection error frame (before close)**
```json
{
  "event": "error",
  "code": 4001,
  "message": "Authentication failed"
}
```

### WebSocket Close Codes
| Code | Meaning |
|------|---------|
| 1000 | Normal closure |
| 4001 | Authentication failed — invalid or missing token |
| 4003 | Forbidden — insufficient role for this channel |
| 4004 | Channel not found |

---

## ENUM REFERENCE

### UserRole
| Value | Description |
|-------|-------------|
| `"admin"` | Full system access |
| `"operator"` | Metro operations staff |
| `"commuter"` | Public user |

### TrainDirection
| Value | Description |
|-------|-------------|
| `"aluva"` | Northbound — towards Aluva (sequence_order decreasing) |
| `"tripunithura"` | Southbound — towards Tripunithura Terminal (sequence_order increasing) |

### TrainStatus
| Value | Description |
|-------|-------------|
| `"moving"` | Train is between stations |
| `"at_station"` | Train is stopped at a station |
| `"out_of_service"` | Train is not in service, excluded from live map |

### AlertType
| Value | Description |
|-------|-------------|
| `"peak_load"` | Passenger demand exceeding normal thresholds |
| `"delay"` | Train running behind schedule |
| `"service_disruption"` | Service interruption or cancellation |
| `"system"` | System-level infrastructure alert |

### AlertSeverity
| Value | Display | Action Required |
|-------|---------|-----------------|
| `"info"` | Blue | Informational only |
| `"warning"` | Yellow | Monitor situation |
| `"critical"` | Red | Immediate action required |

### DemandStatus
| Value | Headway Range | Description |
|-------|---------------|-------------|
| `"PEAK"` | 3–5 min | Maximum frequency, high demand |
| `"NORMAL"` | 6–10 min | Standard operations |
| `"LOW"` | 11–15 min | Reduced frequency, low demand |

### EventImpactLevel
| Value | Description |
|-------|-------------|
| 0 | No event |
| 1 | Minor event (exam season, small gathering) |
| 2 | Moderate event (city event, festival) |
| 3 | Major event (large festival) |
| 4 | Very high impact |
| 5 | Exceptional event (Onam, Thiruvonam) |

---

## STATION REFERENCE

All 25 Blue Line stations in order (sequence_order 0–24):

| sequence_order | name |
|----------------|------|
| 0 | Aluva |
| 1 | Pulinchodu |
| 2 | Companypady |
| 3 | Ambattukavu |
| 4 | Muttom |
| 5 | Kalamassery |
| 6 | Cochin University |
| 7 | Pathadipalam |
| 8 | Edapally |
| 9 | Changampuzha Park |
| 10 | Palarivattom |
| 11 | JLN Stadium |
| 12 | Kaloor |
| 13 | Town Hall |
| 14 | M.G Road |
| 15 | Maharaja's College |
| 16 | Ernakulam South |
| 17 | Kadavanthra |
| 18 | Elamkulam |
| 19 | Vyttila |
| 20 | Thaikoodam |
| 21 | Petta |
| 22 | Vadakkekotta |
| 23 | SN Junction |
| 24 | Tripunithura Terminal |

---

## COMPLETE ENDPOINT SUMMARY

| Method | Path | Auth | Phase |
|--------|------|------|-------|
| GET | /health | Public | ✅ Live |
| GET | /health/ready | Public | ✅ Live |
| POST | /auth/register | Public | ✅ Live |
| POST | /auth/login | Public | ✅ Live |
| POST | /auth/refresh | Public | ✅ Live |
| POST | /auth/logout | Public | ✅ Live |
| GET | /auth/me | Authenticated | ✅ Live |
| GET | /stations | Public | ✅ Live |
| GET | /stations/{id} | Public | ✅ Live |
| POST | /stations | Admin | ✅ Live |
| PATCH | /stations/{id} | Admin | ✅ Live |
| DELETE | /stations/{id} | Admin | ✅ Live |
| POST | /stations/seed | Admin | ✅ Live |
| GET | /trains/live | Public | ✅ Live |
| GET | /trains/{id} | Public | ✅ Live |
| POST | /trains | Admin | ✅ Live |
| PATCH | /trains/{id} | Admin | ✅ Live |
| POST | /trains/seed | Admin | ✅ Live |
| GET | /schedules/train/{id} | Public | ✅ Live |
| GET | /schedules/station/{id} | Public | ✅ Live |
| GET | /schedules/{id} | Public | ✅ Live |
| POST | /schedules | Operator+ | ✅ Live |
| PATCH | /schedules/{id} | Operator+ | ✅ Live |
| DELETE | /schedules/{id} | Operator+ | ✅ Live |
| GET | /predictions/hourly | Operator+ | ✅ Live |
| POST | /ml/forecast | Operator+ | ✅ Live |
| POST | /ml/predict-demand | Operator+ | ✅ Live |
| POST | /ml/optimize-headway | Operator+ | ✅ Live |
| POST | /journey/plan | Public | Phase 4 |
| GET | /journey/eta | Public | Phase 4 |
| GET | /alerts | Public | Phase 4 |
| GET | /alerts/{id} | Public | Phase 4 |
| POST | /alerts | Operator+ | Phase 4 |
| PATCH | /alerts/{id}/resolve | Operator+ | Phase 4 |
| POST | /admin/approve-headway | Admin | Phase 4 |
| POST | /admin/reject-headway | Admin | Phase 4 |
| POST | /admin/trigger-forecast | Admin | Phase 4 |
| GET | /admin/system-status | Admin | Phase 4 |
| WS | /ws/live-trains | Public | Phase 6 |
| WS | /ws/alerts | Public | Phase 6 |
| WS | /ws/dashboard | Admin | Phase 6 |
