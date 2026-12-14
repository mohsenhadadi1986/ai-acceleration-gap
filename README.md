# Civilizational Acceleration Gap

Companion code, figures, interactive explorer, and PDF build for Mohsen Haddadi’s research article:

**Artificial Intelligence Acceleration and the Critical Threshold of Human Civilization**  
*Entropy, Technological Growth, Human Adaptation, and the Risk of Systemic Instability*

This repository implements the paper’s conceptual models as a typed Python package, generates publication figures, serves them through a FastAPI + React explorer, and rebuilds the article PDF with embedded plots—including a nonlinear tipping-point extension discussed in review.

> **Disclaimer.** The equations are **conceptual models**, not established physical laws and **not forecasts** of civilizational crisis. They have not been empirically calibrated for prediction. Thermodynamics and information theory supply related perspectives; they do not prove inevitable collapse. See the paper’s Methodological Note.

---

## Project overview

Artificial intelligence can raise *technological pressure* faster than institutions raise *adaptation capacity*. The **Civilizational Acceleration Gap Hypothesis** summarizes that mismatch with the dimensionless ratio

$$
R(t)=\frac{T(t)}{C(t)}
$$

- $R<1$: capacity exceeds pressure  
- $R=1$: operational parity (model threshold, not an empirical physical critical point)  
- $R>1$: overload relative to the defined capacity  

Persistence, recoverability, and connectivity—not a single crossing—determine significance.

---

## Models (equations)

### Technological pressure, capacity, ratio, crossing time

$$
T(t)=T_0 e^{\alpha t},\qquad
C(t)=C_0 e^{\beta t},\qquad
R(t)=\frac{T_0}{C_0}e^{(\alpha-\beta)t}
$$

$$
t_c=\frac{\ln(C_0/T_0)}{\alpha-\beta}
$$

**Paper example:** $T_0=1$, $C_0=2$, $\alpha=0.3\,\mathrm{yr}^{-1}$, $\beta=0.1\,\mathrm{yr}^{-1}$ ⇒ $t_c=\ln 2/0.2\approx 3.47$ years (illustration only).

### Effective adoption

$$
\frac{dA}{dt}=\lambda(1-A)-\mu A,\qquad
A^\star=\frac{\lambda}{\lambda+\mu}
$$

### Capacity with safe AI use

$$
C=C_0\bigl[1+\eta A Q\bigr],\qquad
R=\frac{T}{C_0[1+\eta A Q]}
$$

### Developer bottleneck

$$
R_{\mathrm{dev}}=\frac{G}{V}
$$

Unvalidated backlog accumulates when $G>V$ for sustained periods.

### Linear systemic stress

$$
\frac{dB}{dt}=a\max(0,R-1)-bB,\qquad
B^\star=\frac{a(R-1)}{b}\quad(R>1)
$$

### Growth comparison

| Model | Equation | Note |
| --- | --- | --- |
| Exponential | $T=T_0 e^{\alpha t}$ | Compounding illustration |
| Super-exponential | $\dot T=\alpha T+\gamma T^2$ | Blow-up $t^\star=\frac1\alpha\ln\bigl(1+\frac{\alpha}{\gamma T_0}\bigr)$ |
| Logistic | $\dot T=rT(1-T/K)$ | Saturating alternative |

### Nonlinear stress / tipping point (extension)

Weakened recovery and optional capacity erosion:

$$
b(B)=\frac{b_0}{1+B/B_c},\qquad
R_{\mathrm{eff}}=R_0(1+\kappa B)
$$

$$
\frac{dB}{dt}=a\max(0,R_{\mathrm{eff}}-1)-b(B)\,B
$$

Can produce bistability and fold bifurcations; recovery time rises near the threshold (**critical slowing down**; Scheffer et al., 2009).

### Shannon entropy helper

$$
H=-\sum_i p_i\log_2 p_i
$$

(e.g. reviewer uncertainty about AI output correctness—not a measure of document volume or truth.)

---

## Repository structure

```text
.
├── src/acceleration_gap/     # Python package (models + figure CLI)
├── tests/                    # pytest suite
├── figures/                  # Generated PNG / SVG / PDF figures
├── backend/                  # FastAPI app
├── frontend/                 # React + TypeScript (Vite) explorer
├── paper/                    # LaTeX source + built PDF
├── docs/screenshots/         # Web app screenshots
├── docker-compose.yml
├── Makefile
├── pyproject.toml
└── requirements.txt
```

---

## Install

Requires **Python ≥ 3.10**, **Node.js ≥ 18**, and (for the PDF) a TeX distribution with `latexmk`.

```bash
# Python package + API + test deps
python -m pip install -e ".[all]"

# Frontend
cd frontend && npm install && cd ..
```

Or: `make install`

---

## Run the models / tests

```bash
python -m pytest -q
# or: make test
```

Example (paper crossing time):

```python
from acceleration_gap import crossing_time
crossing_time(t0=1, c0=2, alpha=0.3, beta=0.1)  # ≈ 3.4657
```

---

## Generate figures

```bash
python -m acceleration_gap.figures -o figures
# or: make figures
```

Outputs (PNG + SVG + PDF) include:

| File | Content |
| --- | --- |
| `01_causal_loop` | Four interacting forces |
| `02_tc_crossing_and_ratio` | $T$ vs $C$, $t_c$, $R(t)$ |
| `03_growth_comparison` | Exp / super-exp / logistic |
| `04_stress_overload` | $B(t)$ under $R>1$ |
| `05_dev_backlog` | $G$ vs $V$ backlog |
| `06_bifurcation_and_slowing` | Tipping point + critical slowing down |
| `07_adoption_curves` | Adoption scenarios |

![T vs C crossing](figures/02_tc_crossing_and_ratio.png)

![Bifurcation and slowing](figures/06_bifurcation_and_slowing.png)

---

## Interactive web app

**Backend (FastAPI)** — default `http://127.0.0.1:8000`  
API docs: `/docs`

```bash
uvicorn backend.app:app --reload --port 8000
# or: make api
```

**Frontend (Vite + React + TypeScript)** — default `http://127.0.0.1:5173`

```bash
cd frontend && npm run dev
# or: make frontend
```

The Vite dev server proxies `/api` to the backend. Adjust sliders to recompute charts live.

### Docker Compose

```bash
docker compose up --build
```

- Web UI: `http://localhost:5173`  
- API: `http://localhost:8000`

---

## Build the paper PDF

```bash
make paper
```

This regenerates figures and runs `latexmk` on `paper/main.tex`. The built artifact is committed as:

- `paper/AI_Acceleration_and_Civilizational_Stability.pdf`
- `paper/main.pdf`

Source faithfully follows the draft article and adds **§ Nonlinear stress feedback and tipping points** with the bifurcation / critical-slowing figures.

---

## Screenshots

Web explorer (local run):

![Web app hero](docs/screenshots/webapp-hero.png)

![Acceleration section](docs/screenshots/webapp-acceleration.png)

---

## License

MIT — see [LICENSE](LICENSE).

---

## Citation

```bibtex
@article{haddadi2025acceleration,
  author  = {Haddadi, Mohsen},
  title   = {Artificial Intelligence Acceleration and the Critical Threshold of Human Civilization},
  year    = {2025},
  note    = {Conceptual models and companion code: https://github.com/mohsenhadadi1986/ai-acceleration-gap}
}
```

---

## Author

**Mohsen Haddadi** — PhD in Physics; TypeScript/Angular and Python developer.
