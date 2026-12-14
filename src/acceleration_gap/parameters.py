"""Single source of truth for model parameters (defaults, ranges, descriptions).

Consumed by:
- FastAPI (validation + /api/parameters endpoint)
- Frontend (ParameterPanel / sliders via the same JSON)
- Figure scripts (defaults)
- Paper worked examples (documented defaults)
"""

from __future__ import annotations

from typing import Any, Literal, TypedDict

ParamType = Literal["float", "int"]


class ParamSpec(TypedDict, total=False):
    key: str
    label: str
    symbol: str
    description: str
    type: ParamType
    default: float
    min: float
    max: float
    step: float
    unit: str


class ModelSpec(TypedDict):
    id: str
    title: str
    section: str
    intuition: str
    equation: str
    notice: list[str]
    parameters: list[ParamSpec]
    endpoint: str


def _p(
    key: str,
    label: str,
    symbol: str,
    description: str,
    default: float,
    min_v: float,
    max_v: float,
    step: float,
    unit: str = "",
    ptype: ParamType = "float",
) -> ParamSpec:
    return {
        "key": key,
        "label": label,
        "symbol": symbol,
        "description": description,
        "type": ptype,
        "default": default,
        "min": min_v,
        "max": max_v,
        "step": step,
        "unit": unit,
    }


MODEL_REGISTRY: list[ModelSpec] = [
    {
        "id": "acceleration_gap",
        "title": "Civilizational Acceleration Gap",
        "section": "The Gap Hypothesis",
        "intuition": (
            "Technological pressure T grows at rate α; adaptation capacity C "
            "grows at rate β. Their ratio R = T/C is the acceleration gap. "
            "When R crosses 1, pressure matches capacity inside this conceptual model."
        ),
        "equation": (
            r"T(t)=T_0 e^{\alpha t},\quad "
            r"C(t)=C_0 e^{\beta t},\quad "
            r"R(t)=\frac{T(t)}{C(t)},\quad "
            r"t_c=\frac{\ln(C_0/T_0)}{\alpha-\beta}"
        ),
        "notice": [
            "Watch t_c shrink as α − β grows.",
            "R = 1 is a model threshold, not an empirical civilizational law.",
            "Try β ≥ α: the gap never crosses from below.",
        ],
        "endpoint": "/api/models/acceleration-gap",
        "parameters": [
            _p("T0", "Initial pressure", "T₀", "Starting technological pressure index", 1.0, 0.1, 5.0, 0.1),
            _p("C0", "Initial capacity", "C₀", "Starting adaptation capacity index", 2.0, 0.1, 10.0, 0.1),
            _p("alpha", "Tech growth rate", "α", "Continuous growth rate of technological pressure", 0.3, 0.01, 1.0, 0.01, "1/yr"),
            _p("beta", "Capacity growth rate", "β", "Continuous growth rate of adaptation capacity", 0.1, 0.0, 1.0, 0.01, "1/yr"),
            _p("t_max", "Time horizon", "t_max", "How far to simulate", 10.0, 1.0, 30.0, 0.5, "yr"),
        ],
    },
    {
        "id": "adoption",
        "title": "AI Adoption Dynamics",
        "section": "Adoption",
        "intuition": (
            "People become effective AI users at rate λ and stop (or lose "
            "effective use) at rate μ. Equilibrium share is A* = λ/(λ+μ) — "
            "access alone never guarantees universal effective use."
        ),
        "equation": r"\frac{dA}{dt}=\lambda(1-A)-\mu A,\qquad A^*=\frac{\lambda}{\lambda+\mu}",
        "notice": [
            "Raise μ (distrust, bans, incidents) and A* falls even if tools are free.",
            "The curve always approaches A*, never overshoots in this linear model.",
        ],
        "endpoint": "/api/models/adoption",
        "parameters": [
            _p("A0", "Initial adoption", "A₀", "Starting effective-use share (0–1)", 0.1, 0.0, 1.0, 0.05),
            _p("lam", "Adoption rate", "λ", "Rate of becoming an effective user", 0.4, 0.01, 2.0, 0.05, "1/yr"),
            _p("mu", "Dropout rate", "μ", "Rate of losing effective use", 0.15, 0.0, 2.0, 0.05, "1/yr"),
            _p("t_max", "Time horizon", "t_max", "How far to simulate", 15.0, 1.0, 40.0, 0.5, "yr"),
        ],
    },
    {
        "id": "capacity_ai",
        "title": "Capacity with Safe AI Use",
        "section": "Adoption",
        "intuition": (
            "Capacity rises only when adoption A is paired with quality/safety Q. "
            "η scales how much that combination helps: C = C₀[1 + η A Q]."
        ),
        "equation": r"C=C_0\bigl[1+\eta A Q\bigr],\qquad R=\frac{T}{C}",
        "notice": [
            "High A with low Q barely helps — quality matters as much as uptake.",
            "This form assumes AI never reduces capacity below baseline.",
        ],
        "endpoint": "/api/models/capacity-ai",
        "parameters": [
            _p("T", "Tech pressure", "T", "Technological pressure at the snapshot", 1.5, 0.1, 5.0, 0.1),
            _p("C0", "Baseline capacity", "C₀", "Capacity without AI assistance", 1.0, 0.1, 5.0, 0.1),
            _p("A", "Effective adoption", "A", "Share using AI effectively", 0.5, 0.0, 1.0, 0.05),
            _p("Q", "Quality / safety", "Q", "How reliably and safely AI is used", 0.7, 0.0, 1.0, 0.05),
            _p("eta", "AI contribution", "η", "Strength of safe AI's boost to capacity", 0.5, 0.0, 3.0, 0.1),
        ],
    },
    {
        "id": "dev_bottleneck",
        "title": "Developer Validation Bottleneck",
        "section": "Adoption",
        "intuition": (
            "AI can generate changes faster than teams can review and ship them. "
            "When G > V, unvalidated backlog accumulates — a team-level analogy "
            "for institutional oversight lagging technology."
        ),
        "equation": r"R_{\mathrm{dev}}=\frac{G}{V},\qquad \frac{dU}{dt}=\max(0,G-V)",
        "notice": [
            "Set G just above V and watch the backlog grow linearly.",
            "More generation without more validation does not mean more reliable software.",
        ],
        "endpoint": "/api/models/dev-bottleneck",
        "parameters": [
            _p("G", "Generation rate", "G", "AI-assisted work generated per time", 1.4, 0.1, 5.0, 0.1),
            _p("V", "Validation rate", "V", "Review/test/deploy throughput per time", 1.0, 0.1, 5.0, 0.1),
            _p("U0", "Initial backlog", "U₀", "Starting unvalidated work", 0.0, 0.0, 10.0, 0.5),
            _p("t_max", "Time horizon", "t_max", "How far to simulate", 12.0, 1.0, 40.0, 0.5),
        ],
    },
    {
        "id": "stress",
        "title": "Linear Accumulated Stress",
        "section": "Stress & Instability",
        "intuition": (
            "When R stays above 1, unresolved problems pile up. Linear recovery "
            "at rate b pulls stress toward a finite plateau B* = a(R−1)/b — "
            "overload alone does not imply infinite collapse."
        ),
        "equation": r"\frac{dB}{dt}=a\max(0,R-1)-bB,\qquad B^*=\frac{a(R-1)}{b}",
        "notice": [
            "Raise R and the plateau B* rises proportionally.",
            "Faster recovery (larger b) lowers the plateau.",
        ],
        "endpoint": "/api/models/stress",
        "parameters": [
            _p("R", "Acceleration ratio", "R", "Fixed overload ratio T/C", 1.5, 0.5, 3.0, 0.05),
            _p("B0", "Initial stress", "B₀", "Starting unresolved stress", 0.0, 0.0, 5.0, 0.1),
            _p("a", "Accumulation strength", "a", "How fast overload creates stress", 1.0, 0.1, 5.0, 0.1),
            _p("b", "Recovery rate", "b", "Linear recovery strength", 0.5, 0.05, 3.0, 0.05, "1/time"),
            _p("t_max", "Time horizon", "t_max", "How far to simulate", 15.0, 1.0, 40.0, 0.5),
        ],
    },
    {
        "id": "nonlinear_stress",
        "title": "Nonlinear Stress & Tipping Points",
        "section": "Stress & Instability",
        "intuition": (
            "If stress weakens recovery — b(B)=b₀/(1+B/B_c) — overload can "
            "drive a tipping point: beyond a critical R, no finite equilibrium "
            "exists. Near the threshold, recovery after a kick slows "
            "(critical slowing down; Scheffer et al. 2009)."
        ),
        "equation": (
            r"\frac{dB}{dt}=a\max(0,R-1)-\frac{b_0}{1+B/B_c}B,"
            r"\quad R_{\mathrm{crit}}=1+\frac{b_0 B_c}{a}"
        ),
        "notice": [
            "Slide R toward R_crit and watch B* explode.",
            "Recovery time τ rises sharply near the threshold — an early-warning hint.",
            "This is a conceptual teaching model, not a calibrated forecast.",
        ],
        "endpoint": "/api/models/nonlinear-stress",
        "parameters": [
            _p("R", "Acceleration ratio", "R", "Control parameter (overload)", 1.4, 0.8, 2.5, 0.02),
            _p("B0", "Initial stress", "B₀", "Starting stress", 0.1, 0.0, 5.0, 0.1),
            _p("a", "Accumulation strength", "a", "Overload → stress conversion", 1.0, 0.1, 5.0, 0.1),
            _p("b0", "Baseline recovery", "b₀", "Recovery rate when stress is near zero", 0.8, 0.1, 3.0, 0.05),
            _p("Bc", "Recovery half-stress", "B_c", "Stress level that halves recovery", 1.0, 0.2, 5.0, 0.1),
            _p("t_max", "Time horizon", "t_max", "How far to simulate", 20.0, 2.0, 60.0, 1.0),
        ],
    },
    {
        "id": "growth",
        "title": "Growth Model Comparison",
        "section": "Growth Dynamics",
        "intuition": (
            "Exponential growth has a constant doubling time. Super-exponential "
            "positive feedback can blow up in finite mathematical time t* — a "
            "property of the equation, not proof that reality is unbounded. "
            "Logistic growth saturates at capacity K."
        ),
        "equation": (
            r"\dot T=\alpha T;\quad "
            r"\dot T=\alpha T+\gamma T^2,\; "
            r"t^*=\frac1\alpha\ln\!\bigl(1+\frac{\alpha}{\gamma T_0}\bigr);\quad "
            r"\dot T=rT(1-T/K)"
        ),
        "notice": [
            "Compare how quickly each curve rises for the same early slope.",
            "t* is a mathematical singularity, not a civilizational deadline.",
        ],
        "endpoint": "/api/models/growth",
        "parameters": [
            _p("T0", "Initial level", "T₀", "Starting technological index", 1.0, 0.1, 5.0, 0.1),
            _p("alpha", "Linear rate", "α", "Exponential / feedback linear rate", 0.3, 0.05, 1.0, 0.05),
            _p("gamma", "Quadratic feedback", "γ", "Strength of T² positive feedback", 0.05, 0.001, 0.3, 0.005),
            _p("r", "Logistic rate", "r", "Intrinsic logistic growth rate", 0.5, 0.05, 2.0, 0.05),
            _p("K", "Carrying capacity", "K", "Logistic saturation level", 10.0, 2.0, 50.0, 1.0),
            _p("t_max", "Time horizon", "t_max", "How far to simulate", 8.0, 1.0, 20.0, 0.5),
        ],
    },
    {
        "id": "entropy",
        "title": "Shannon Entropy",
        "section": "Information",
        "intuition": (
            "Entropy H measures uncertainty in a probability distribution — "
            "for example, a reviewer's belief that AI output is correct. "
            "Volume of generated content is not the same as informational uncertainty."
        ),
        "equation": r"H(X)=-\sum_i p_i\log_2 p_i",
        "notice": [
            "Uncertainty peaks at p = 0.5 (1 bit for a binary question).",
            "A million near-duplicate docs can raise storage without raising H.",
        ],
        "endpoint": "/api/models/entropy",
        "parameters": [
            _p("p", "P(correct)", "p", "Probability AI output is judged correct", 0.7, 0.0, 1.0, 0.01),
        ],
    },
]


def get_model(model_id: str) -> ModelSpec:
    for model in MODEL_REGISTRY:
        if model["id"] == model_id:
            return model
    raise KeyError(f"Unknown model id: {model_id}")


def defaults_for(model_id: str) -> dict[str, float]:
    model = get_model(model_id)
    return {p["key"]: float(p["default"]) for p in model["parameters"]}


def registry_payload() -> dict[str, Any]:
    """JSON payload for GET /api/parameters — consumed by the frontend."""
    return {
        "version": "0.1.0",
        "disclaimer": (
            "All models are conceptual teaching tools, not empirical forecasts "
            "of civilizational outcomes."
        ),
        "models": MODEL_REGISTRY,
    }
