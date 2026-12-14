# When AI Generates Faster Than We Can Verify

Educational companion to Mohsen Haddadi’s article  
**“When AI Generates Faster Than We Can Verify: Backlog, Overload and Tipping Points”**  
*(subtitle: a software-team model of generation vs validation, with a closing civilizational analogy).*

**Storyline:** gap problem → software-team model → tipping on \(R_{\mathrm{dev}}\) → test with PR data → civilizational analogy last.  
Models are **conceptual teaching tools**, not forecasts.

---

## Quick start (Docker Compose)

```bash
git clone https://github.com/mohsenhadadi1986/ai-acceleration-gap.git
cd ai-acceleration-gap
cp .env.example .env   # optional
docker compose up --build
```

| What | URL |
|------|-----|
| **Frontend** | http://localhost:3000 |
| **API docs** | http://localhost:8000/docs |
| **Health** | http://localhost:8000/api/v1/health |

Hot reload: `docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build`  
Production / ai-eos.it: see [DEPLOYMENT.md](DEPLOYMENT.md). Architecture: [ARCHITECTURE.md](ARCHITECTURE.md).

---

## Headline result

With AI adoption $A$ and quality $Q$:

\[
G=G_0(1+gA),\quad V=V_0(1+\eta Q A)
\qquad\Rightarrow\qquad
\frac{d}{dA}\Bigl(\frac{G}{V}\Bigr)>0 \iff g>\eta Q.
\]

**Plain language:** AI worsens the overload ratio as adoption rises exactly when generation gains outrun quality-weighted verification gains.

Operational core (same units): $R_{\mathrm{dev}}=G/V$, $\mathrm{d}W/\mathrm{d}t=G-V$.  
Tipping control: $R_{\mathrm{dev0}}=G/V_0$ (eroded validation), **not** civilizational $R_0=T/C_0$.  
Civilizational $R=T/C$ is a **closing analogy** only.

---

## Learning objectives

1. Measure $G$, $V$, backlog $W$ (open PRs awaiting review) in matching units.  
2. State and use the condition $g>\eta Q$; estimate $\hat g$ / $\widehat{\eta Q}$ from before/after windows.  
3. Derive / explore the erosion tipping threshold $B_c$ on $R_{\mathrm{dev0}}$.  
4. See why a *smooth* tip yields critical slowing / EWS.  
5. Try the ideas on public GitHub PR weeks, a CSV, or the committed `fastapi/fastapi` snapshot.  
6. Keep physics as myth-vs-fact literacy, not the social backbone.

---

## Repository structure

```
content/                SSOT lesson prose + parameters (YAML) for app + paper
src/acceleration_gap/   Shared simulation package
backend/                Layered FastAPI + Postgres/Alembic + GitHub metrics
frontend/               React lessons (registry-driven)
data/examples/          Committed public-repo CSV snapshot (offline demos)
figures/                Generated plots
paper/                  Educational LaTeX + PDF
docker-compose*.yml     Local / dev / prod
```

---

## Verified data

| Source | Claim used | URL |
|--------|------------|-----|
| IEA *Key Questions on Energy and AI* (Apr 2026) | ~485 TWh (2025) → ~950 TWh (2030) | https://www.iea.org/reports/key-questions-on-energy-and-ai |
| Stack Overflow 2025 | ~84% use/plan AI; ~46% distrust accuracy | https://survey.stackoverflow.co/2025/ai |
| Stack Overflow 2026 | ~83% use ≥1 AI tool; trust often conditional | https://survey.stackoverflow.co/2026/ai/data |
| DORA 2025 | AI as amplifier; ~90% use AI at work | https://dora.dev/research/2025/dora-report/ |
| fastapi/fastapi snapshot | Weekly opened/merged 2026-W26–W51 (descriptive only) | `data/examples/` |

---

## Disclaimer

Conceptual models only — not civilizational forecasts. Merged/week is throughput, not review capacity. MIT License — see [LICENSE](LICENSE).

## Citation

```bibtex
@article{haddadi_ai_verification_gap,
  author  = {Haddadi, Mohsen},
  title   = {When AI Generates Faster Than We Can Verify: Backlog, Overload and Tipping Points},
  year    = {2026},
  note    = {Educational repository: https://github.com/mohsenhadadi1986/ai-acceleration-gap}
}
```
