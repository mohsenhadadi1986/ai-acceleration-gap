# AI Acceleration Gap

Educational companion to Mohsen Haddadi’s research article  
**“Artificial Intelligence Acceleration and the Critical Threshold of Human Civilization.”**

Intuition before math · every symbol in plain language · worked examples · interactive exploration.  
Models are **conceptual teaching tools**, not forecasts.

---

## Quick start (Docker Compose)

Primary, zero-config path on Windows / macOS / Linux:

```bash
git clone https://github.com/mohsenhadadi1986/ai-acceleration-gap.git
cd ai-acceleration-gap
cp .env.example .env   # optional — defaults already work
docker compose up --build
```

| What | URL |
|------|-----|
| **Frontend** | http://localhost:3000 |
| **API docs (OpenAPI)** | http://localhost:8000/docs |
| **Health** | http://localhost:8000/api/v1/health |

Compose starts **PostgreSQL**, runs **Alembic migrations**, **seeds paper presets**, serves the **FastAPI** backend, and the **React** frontend (nginx).

Hot-reload development overlay:

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build
```

- Frontend (Vite HMR): http://localhost:5173  
- API: http://localhost:8000  

Production / ai-eos.it overlay: see [DEPLOYMENT.md](DEPLOYMENT.md). Architecture: [ARCHITECTURE.md](ARCHITECTURE.md).

---

## Overview

The **Civilizational Acceleration Gap Hypothesis** compares technological pressure \(T(t)\) with societal adaptation capacity \(C(t)\):

\[
R(t)=\frac{T(t)}{C(t)}
\]

- \(R<1\): capacity exceeds pressure (headroom)  
- \(R=1\): model parity threshold (not an empirical civilizational law)  
- \(R>1\): overload relative to defined capacity  

Unequal exponential growth yields a crossing time

\[
t_c=\frac{\ln(C_0/T_0)}{\alpha-\beta}
\]

**Worked example** (hypothetical): \(T_0=1\), \(C_0=2\), \(\alpha=0.3/\mathrm{yr}\), \(\beta=0.1/\mathrm{yr}\) → \(t_c=\ln 2/0.2\approx 3.47\) years. This is **not** a crisis forecast.

---

## Models (equations + one-line intuition)

| Model | Equation | Plain explanation |
|-------|----------|-------------------|
| Gap | \(T=T_0 e^{\alpha t},\ C=C_0 e^{\beta t},\ R=T/C\) | Pressure and capacity grow at different rates; \(R\) is the gap. |
| Crossing | \(t_c=\ln(C_0/T_0)/(\alpha-\beta)\) | Time when pressure first matches capacity (if \(\alpha>\beta\), \(T_0<C_0\)). |
| Adoption | \(\dot A=\lambda(1-A)-\mu A,\ A^*=\lambda/(\lambda+\mu)\) | People start/stop effective use; access ≠ universal adoption. |
| Capacity + AI | \(C=C_0[1+\eta A Q]\) | Capacity rises only with *effective* and *safe* use. |
| Dev bottleneck | \(R_{\mathrm{dev}}=G/V,\ \dot U=\max(0,G-V)\) | Generation ahead of validation builds unvalidated backlog. |
| Linear stress | \(\dot B=a\max(0,R-1)-bB,\ B^*=a(R-1)/b\) | Overload raises stress to a finite plateau. |
| Nonlinear tipping | \(b(B)=b_0/(1+B/B_c),\ R_{\mathrm{crit}}=1+b_0 B_c/a\) | Weakened recovery → tipping; critical slowing near threshold (Scheffer et al. 2009). |
| Growth | exponential / \(\dot T=\alpha T+\gamma T^2\) / logistic | Compare compounding, feedback blow-up \(t^*\), and saturation. |
| Shannon entropy | \(H=-\sum p_i\log_2 p_i\) | Uncertainty in a distribution (e.g. “is this AI output correct?”). |

---

## Learning objectives

After exploring the lessons you should be able to:

1. Explain \(R(t)=T(t)/C(t)\) in plain language and why \(R=1\) is a *model* threshold.  
2. Compute and interpret the worked \(t_c\approx 3.47\) yr example.  
3. Distinguish tool access from effective adoption \(A^*\) and quality \(Q\).  
4. Relate developer generation/validation mismatch to institutional oversight lag.  
5. Contrast linear stress plateaus with nonlinear tipping and critical slowing down.  
6. State the methodological disclaimer: conceptual models ≠ calibrated forecasts.

---

## Repository structure

```
src/acceleration_gap/   Shared simulation package (single source of math + param registry)
backend/                FastAPI layered app (api / schemas / models / services / repos / db / core)
frontend/               React + TypeScript educational UI (reusable lesson components)
figures/                Generated PNG + SVG + PDF plots
paper/                  Educational LaTeX source + built PDF
notebooks/              Optional step-by-step tutorials
scripts/                Figure generation CLI
docker-compose*.yml     Local (primary), dev hot-reload, production overlays
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for the layer diagram.

---

## Install / run without Docker (optional)

**Python package & tests**

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev,api]"
pip install -r backend/requirements.txt
pytest -q tests backend/tests
```

**Backend** (SQLite by default)

```bash
cd backend
export DATABASE_URL=sqlite:///./acceleration_gap.db
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

**Frontend**

```bash
cd frontend
cp ../.env.example ../.env   # or set VITE_API_BASE_URL
npm install
npm run dev -- --port 5173
```

**Figures & PDF**

```bash
make figures          # → figures/*.png,svg,pdf
make pdf              # regenerates figures + builds paper PDF
```

Built PDF: `paper/AI_Acceleration_and_Civilizational_Stability.pdf`

---

## Figures

| File | Content |
|------|---------|
| `01_causal_loop` | Four interacting forces |
| `02_gap_crossing` | \(T\) vs \(C\), \(t_c\), \(R(t)\) |
| `03_growth_comparison` | Exponential / super-exponential / logistic |
| `04_stress_overload` | \(B(t)\) under overload |
| `05_dev_backlog` | \(G\), \(V\), backlog \(U\) |
| `06_bifurcation_csd` | Bifurcation + critical slowing down |
| `07_adoption` | Adoption curves |

---

## Disclaimer

The equations for technological pressure, adaptation capacity, adoption, and systemic stress are **proposed conceptual models**. They are not established physical laws, have not been empirically calibrated for civilizational prediction, and must be tested with appropriate operational data before drawing predictive conclusions. Thermodynamics and information theory supply related perspectives — not interchangeable proofs of civilizational collapse.

---

## License

MIT — see [LICENSE](LICENSE).

---

## Citation

```bibtex
@article{haddadi_ai_acceleration_gap,
  author  = {Haddadi, Mohsen},
  title   = {Artificial Intelligence Acceleration and the Critical Threshold of Human Civilization},
  year    = {2026},
  note    = {Educational repository: https://github.com/mohsenhadadi1986/ai-acceleration-gap}
}
```
