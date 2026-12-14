# Architecture

```
content/*.yaml  ──SSOT──►  registry_payload()  ──►  FastAPI /parameters
                     │                         └──►  React LessonSection
                     └──►  paper intuition (shared prose)

frontend  ──HTTP──►  backend/app
                       api/v1/endpoints  (models, scenarios, github)
                       services/         (calls acceleration_gap + GitHub)
                       repositories/     (Scenario CRUD)
                       db/ + Alembic

src/acceleration_gap/   team_flow, erosion, smooth_tipping, stochastic_ews, …
figures.py              publication plots
```

## Compose DB

`DATABASE_URL` defaults to host `db`. Entrypoint probes `db` then `host.docker.internal`
(with `extra_hosts: host-gateway`) so local Linux remains robust if bridge TCP fails.
Production override keeps internal `db` only.

## Content SSOT

Lesson order, intuition, equations, notices, and parameter specs live under `content/`.
The Python package loads them; the frontend never hard-codes per-model pages.
