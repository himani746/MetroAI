# Kochi Metro Intelligence V2

An AI-powered smart transit platform for Kochi Metro — real-time train tracking, LSTM-based passenger demand forecasting, and dynamic headway optimization.

---

## Project Structure

```
├── backend/        FastAPI backend, ML serving, PostgreSQL, Redis, Celery
├── frontend/       React 19 + TypeScript dashboard
├── ml/             LSTM training scripts and dataset
├── docker/         Dockerfiles and Nginx config
├── docs/           Architecture, API contracts, schema, PRD
├── docker-compose.yml
└── docker-compose.prod.yml
```

---

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js 20+ (frontend dev only)
- Python 3.12+ (ML training only)

### Run with Docker

```bash
docker-compose up --build
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |

### Frontend (dev)

```bash
cd frontend
npm install
npm run dev
```

### Backend (dev)

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

---

## ML

### Retrain the LSTM model

```bash
python ml/train_model.py
```

Saves artifacts to `backend/ml_assets/`.

### Run a manual forecast

```bash
python ml/run_date_prediction.py
# Enter date when prompted: YYYY-MM-DD
```

---

## Fleet Configuration

| Parameter | Value |
|-----------|-------|
| Fleet size | 25 trains (max) |
| Default simulation trains | 6 |
| Capacity per train | 975 passengers |
| Min headway | 3 min |
| Max headway | 15 min |

---

## Docs

See the [`docs/`](./docs/README.md) folder for full documentation:

- [Architecture](./docs/architecture.md)
- [API Contracts](./docs/api-contracts.md)
- [Database Schema](./docs/database-schema.md)
- [ML & Optimization](./docs/ml-optimization.md)
- [PRD](./docs/prd.md)
- [Contributing](./docs/contributing.md)
