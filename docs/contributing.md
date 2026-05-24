# Contributing & Engineering Standards

## Code Quality

- Production-grade code only — no prototypes or placeholders
- Small, single-responsibility modules
- Composition over inheritance
- Async/await consistently throughout
- Environment variables for all config — never hardcode secrets
- Loading and error states on every async operation

---

## Backend Rules

- FastAPI + Pydantic v2 for all endpoints
- Repository pattern for all DB access — no raw queries in services
- Centralized exception handling via `app/core/exceptions.py`
- Structured JSON error responses — never expose stack traces
- REST only, proper HTTP status codes
- JWT auth on all protected routes, RBAC enforced at handler level

---

## Frontend Rules

- TypeScript strict mode, functional components only
- Zustand for all global state — no prop drilling
- No inline styles — TailwindCSS classes only
- No hardcoded API URLs — use environment variables
- Consume only endpoints defined in [api-contracts.md](./api-contracts.md)
- Clean component separation: UI primitives in `components/ui/`, page logic in `features/`

---

## Security

- Passwords hashed with bcrypt
- JWT access tokens stored in memory (not localStorage)
- Refresh tokens as httpOnly cookies
- Rate limiting on all public endpoints
- CORS restricted to known origins
- All inputs validated via Pydantic (backend) or Zod (frontend)

---

## Performance

- Lazy load heavy pages
- Redis cache for ML forecasts (55-min TTL)
- Avoid redundant API calls — use React Query for deduplication
- WebSocket for live data — no polling

---

## Git Workflow

- Meaningful commit messages: `feat:`, `fix:`, `refactor:`, `docs:`
- PR-sized changes — one concern per branch
- Never overwrite entire files unless replacing the whole module
- Separate frontend and backend concerns in commits

---

## AI Agent Boundaries

| Agent | Owns | Must Not Touch |
|-------|------|----------------|
| Backend (Amazon Q) | FastAPI, ML, DB, Celery, WebSocket | React components, CSS, frontend architecture |
| Frontend (Claude) | React, TypeScript, TailwindCSS, Zustand | FastAPI endpoints, DB schema, ML code |

Frontend agent must only consume APIs defined in [api-contracts.md](./api-contracts.md). Never invent new endpoints.
