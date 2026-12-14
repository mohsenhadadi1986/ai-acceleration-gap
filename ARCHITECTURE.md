# Architecture

Educational stack for the **Civilizational Acceleration Gap Hypothesis**.
Math is implemented once and reused everywhere.

```
┌──────────────────────────────────────────────────────────────────┐
│  frontend/  (React + TypeScript + Vite)                          │
│  LessonSection ← ParameterPanel ← registry JSON                  │
│       │              ModelChart / EquationBlock                  │
│       │              ScenarioPanel (save/load)                   │
│       ▼                                                          │
│  api/client.ts  ──HTTP──►  backend FastAPI                       │
└──────────────────────────────────────────────────────────────────┘
                                 │
         ┌───────────────────────┼───────────────────────┐
         ▼                       ▼                       ▼
┌─────────────────┐   ┌─────────────────────┐   ┌────────────────┐
│ /models/*       │   │ /scenarios CRUD     │   │ /parameters     │
│ simulate        │   │ PostgreSQL via      │   │ registry       │
└────────┬────────┘   │ SQLAlchemy+Alembic  │   └────────┬───────┘
         │            └──────────┬──────────┘            │
         ▼                       │                       │
┌────────────────────────────────┴───────────────────────┴───────┐
│  src/acceleration_gap/   SHARED SIMULATION PACKAGE               │
│  parameters.py  (single param registry: defaults/ranges/text)    │
│  services.py    (run_model)                                      │
│  crossing / adoption / stress / nonlinear_stress / growth / …    │
│  figures.py     (publication plots → figures/)                   │
└──────────────────────────────────────────────────────────────────┘
         ▲
         │ reused by
   scripts/generate_figures.py   paper/ (LaTeX embeds figures/)
```

## Backend layers (`backend/app/`)

| Layer | Role |
|-------|------|
| `api/v1/endpoints/` | Thin HTTP routers |
| `schemas/` | Pydantic request/response models |
| `models/` | SQLAlchemy ORM (`Scenario`) |
| `services/` | Business logic; calls `acceleration_gap` |
| `repositories/` | CRUD persistence |
| `db/` | Engine, session, declarative base |
| `core/` | Settings (`pydantic-settings`), logging |
| `migrations/` | Alembic (auto-run on container start) |

## Frontend DRY patterns

- **One lesson component** (`LessonSection`) driven by the registry — no copy-pasted pages per model.
- Shared `ParameterSlider` / `ParameterPanel`, `ModelChart`, `EquationBlock`, `ExplanationCard`.
- `useModel` debounces slider changes and calls the API.
- `chartAdapters` maps heterogeneous payloads into the generic chart.

## Configuration

| Variable | Purpose |
|----------|---------|
| `DATABASE_URL` | Postgres in Docker; SQLite OK for local tests |
| `CORS_ORIGINS` | Browser origins allowed to call the API |
| `VITE_API_BASE_URL` | Frontend → API base (build-time) |
| `VITE_BASE_PATH` | SPA base path (`/` local, `/acceleration-gap/` on ai-eos.it) |

## Compose variants

- `docker-compose.yml` — primary local path (Postgres + API + nginx frontend)
- `docker-compose.dev.yml` — hot reload (Vite :5173, uvicorn --reload)
- `docker-compose.prod.yml` — VPS / ai-eos.it (no public DB port; nginx only)
