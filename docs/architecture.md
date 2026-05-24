# Architecture & Tech Stack

## System Overview

```
React Frontend
      ↓  REST / WebSocket
FastAPI Backend
      ↓
PostgreSQL ←→ Redis (cache + pub/sub)
      ↓
TensorFlow LSTM (ML inference via Celery)
```

---

## Frontend

| Concern | Library |
|---------|---------|
| Framework | React 19 + TypeScript (strict) |
| Build | Vite |
| Styling | TailwindCSS |
| State | Zustand |
| Routing | React Router |
| HTTP | Axios |
| Charts | Recharts |
| Animation | Framer Motion |
| Maps | React Leaflet |

### Folder Structure

```
frontend/src/
├── components/        # Shared UI primitives (Button, Card, Modal…)
├── features/          # Page-level feature modules (dashboard, analytics, admin…)
├── hooks/             # Reusable React hooks
├── services/          # API service layer (one file per domain)
├── store/             # Zustand stores
├── types/             # TypeScript type definitions
└── utils/             # Formatters, constants, helpers
```

---

## Backend

| Concern | Library |
|---------|---------|
| Framework | FastAPI (Python 3.12) |
| ORM | SQLAlchemy (async) |
| Validation | Pydantic v2 |
| Database | PostgreSQL |
| Cache / Pub-Sub | Redis |
| Task Queue | Celery |
| ML Runtime | TensorFlow |
| Migrations | Alembic |

### Folder Structure

```
backend/app/
├── api/v1/            # Route handlers (one file per domain)
├── core/              # Logging, exceptions, middleware, security
├── db/                # Session factory, base model
├── ml/                # LSTM predictor, headway optimizer, model loader
├── models/            # SQLAlchemy ORM models
├── repositories/      # DB access layer (repository pattern)
├── schemas/           # Pydantic request/response schemas
├── services/          # Business logic layer
├── websocket/         # WebSocket manager, broadcaster, handlers
└── workers/           # Celery tasks (prediction, alerts, simulation)
```

---

## Authentication

- JWT access tokens (30 min expiry, stored in memory)
- Refresh tokens (7 day expiry, httpOnly cookie)
- Role-based access control

| Role | Level | Access |
|------|-------|--------|
| `commuter` | 1 | Public read-only |
| `operator` | 2 | Predictions, schedules, alerts |
| `admin` | 3 | Full access + writes + admin controls |

---

## Real-Time Architecture

```
Celery Worker → Redis Pub/Sub → WebSocket Broadcaster → Connected Clients
```

| Channel | Auth | Push Frequency |
|---------|------|----------------|
| `/ws/live-trains` | Public | Every 500ms |
| `/ws/alerts` | Public | On event |
| `/ws/dashboard` | Admin | On event |

---

## ML Pipeline

```
metro_data_with_events.csv
        ↓
  Preprocessing (scaler_v3.pkl)
        ↓
  LSTM Training (metro_lstm_model_v3.h5)
        ↓
  Recursive 24-hour Forecast (Predictor)
        ↓
  Headway Optimizer (fleet-aware)
        ↓
  REST API + WebSocket Push
```

See [ml-optimization.md](./ml-optimization.md) for optimizer details.

---

## Deployment

| Layer | Platform |
|-------|----------|
| Frontend | Vercel |
| Backend API | Docker + AWS EC2 |
| Worker | Docker (separate container) |
| Database | PostgreSQL |
| Cache | Redis |
| Reverse Proxy | Nginx (`docker/nginx.conf`) |

### Production Docker Setup

Production uses two compose files layered together:

```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up
```

`docker-compose.prod.yml` applies production overrides:
- All internal ports (DB, Redis, API, Flower) are closed to the host — traffic flows through Nginx only
- Nginx listens on ports 80 and 443 with SSL via Let's Encrypt
- Resource limits: API capped at 1 CPU / 1 GB RAM; Worker at 2 CPU / 2 GB RAM (ML inference is CPU-heavy)
- All services set to `restart: always`

### Nginx

`docker/nginx.conf` handles:
- Rate limiting: 100 req/min on `/api/`, 20 req/min on `/api/v1/auth/`
- WebSocket upgrade headers for `/ws/` routes (1-hour read/send timeout)
- Gzip compression for JSON and JS responses
- Health check endpoint (`/api/v1/health`) bypasses rate limiting
