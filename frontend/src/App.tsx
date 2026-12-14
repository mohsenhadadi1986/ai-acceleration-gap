import { useMemo, useState } from "react";
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  ReferenceLine,
} from "recharts";
import { api } from "./api";
import { Section } from "./components/Section";
import { SliderField } from "./components/SliderField";
import { useModel } from "./hooks/useModel";

const chartMargin = { top: 8, right: 16, left: 0, bottom: 4 };
const tickFmt = (v: number) =>
  Number.isFinite(v) ? (Math.abs(v) >= 10 ? v.toFixed(0) : v.toFixed(2)) : "";

function zipSeries(t: number[], series: Record<string, (number | null)[]>) {
  return t.map((ti, i) => {
    const row: Record<string, number | null> = { t: ti };
    for (const [key, values] of Object.entries(series)) {
      row[key] = values[i] ?? null;
    }
    return row;
  });
}

export default function App() {
  const [t0, setT0] = useState(1);
  const [c0, setC0] = useState(2);
  const [alpha, setAlpha] = useState(0.3);
  const [beta, setBeta] = useState(0.1);

  const [lam, setLam] = useState(0.4);
  const [mu, setMu] = useState(0.15);
  const [a0, setA0] = useState(0.05);

  const [rStress, setRStress] = useState(1.5);
  const [aStress, setAStress] = useState(1.0);
  const [bRate, setBRate] = useState(0.5);

  const [gAlpha, setGAlpha] = useState(0.25);
  const [gamma, setGamma] = useState(0.04);
  const [logisticR, setLogisticR] = useState(0.45);
  const [k, setK] = useState(12);

  const [gHigh, setGHigh] = useState(1.8);
  const [vRate, setVRate] = useState(1.0);

  const [kappa, setKappa] = useState(0.35);
  const [bc, setBc] = useState(1.5);
  const [b0Rec, setB0Rec] = useState(0.8);
  const [trajR, setTrajR] = useState(1.3);

  const [pCorrect, setPCorrect] = useState(0.55);

  const acceleration = useModel(
    () => api.acceleration({ t0, c0, alpha, beta, t_max: 8, n_points: 180 }),
    [t0, c0, alpha, beta]
  );
  const adoption = useModel(
    () => api.adoption({ a0, lambda: lam, mu, t_max: 20, n_points: 180 }),
    [a0, lam, mu]
  );
  const stress = useModel(
    () =>
      api.stress({
        r: rStress,
        a: aStress,
        b_rate: bRate,
        b0: 0,
        t_max: 25,
        n_points: 200,
      }),
    [rStress, aStress, bRate]
  );
  const growth = useModel(
    () =>
      api.growth({
        t0: 1,
        alpha: gAlpha,
        gamma,
        r: logisticR,
        k,
        t_max: 8,
        n_points: 200,
      }),
    [gAlpha, gamma, logisticR, k]
  );
  const backlog = useModel(
    () =>
      api.devBottleneck({
        g_low: 1.1,
        g_high: gHigh,
        switch_time: 8,
        v: vRate,
        backlog0: 0,
        t_max: 20,
        n_points: 201,
      }),
    [gHigh, vRate]
  );
  const nonlinear = useModel(
    () =>
      api.nonlinearStress({
        a: 1,
        b0: b0Rec,
        bc,
        kappa,
        r_min: 0.6,
        r_max: 2.2,
        n_r: 100,
        trajectory_r: trajR,
        trajectory_b0: 0.2,
        t_max: 40,
      }),
    [b0Rec, bc, kappa, trajR]
  );
  const entropy = useModel(
    () => api.entropy([pCorrect, 1 - pCorrect]),
    [pCorrect]
  );

  const accelData = useMemo(() => {
    if (!acceleration.data) return [];
    return zipSeries(acceleration.data.t, {
      T: acceleration.data.T,
      C: acceleration.data.C,
      R: acceleration.data.R,
    });
  }, [acceleration.data]);

  const adoptData = useMemo(() => {
    if (!adoption.data) return [];
    return zipSeries(adoption.data.t, { A: adoption.data.A });
  }, [adoption.data]);

  const stressData = useMemo(() => {
    if (!stress.data) return [];
    return zipSeries(stress.data.t, { B: stress.data.B });
  }, [stress.data]);

  const growthData = useMemo(() => {
    if (!growth.data) return [];
    return zipSeries(growth.data.t, {
      exponential: growth.data.exponential,
      super_exponential: growth.data.super_exponential,
      logistic: growth.data.logistic,
    });
  }, [growth.data]);

  const backlogData = useMemo(() => {
    if (!backlog.data) return [];
    return zipSeries(backlog.data.t, {
      G: backlog.data.G,
      V: backlog.data.V,
      backlog: backlog.data.backlog,
    });
  }, [backlog.data]);

  const bifData = useMemo(() => {
    if (!nonlinear.data) return [];
    const b = nonlinear.data.bifurcation;
    return zipSeries(b.R, {
      low: b.B_stable_low,
      high: b.B_stable_high,
      unstable: b.B_unstable,
    });
  }, [nonlinear.data]);

  const slowData = useMemo(() => {
    if (!nonlinear.data) return [];
    return zipSeries(nonlinear.data.slowing.R, {
      tau: nonlinear.data.slowing.recovery_time,
    });
  }, [nonlinear.data]);

  return (
    <div className="app-shell">
      <header className="hero">
        <h1 className="brand">Civilizational Acceleration Gap</h1>
        <p className="hero-lead">
          Interactive exploration of conceptual models from Mohsen Haddadi&apos;s
          article on AI acceleration, adaptation capacity, and systemic stress.
        </p>
        <div className="equation">R(t) = T(t) / C(t)</div>
        <p className="disclaimer">
          Models are conceptual illustrations—not calibrated forecasts of
          civilizational outcomes. Thermodynamics and information theory supply
          related perspectives, not proofs of inevitable collapse.
        </p>
      </header>

      <nav className="toc" aria-label="Sections">
        <a href="#acceleration">Acceleration</a>
        <a href="#adoption">Adoption</a>
        <a href="#stress">Stress</a>
        <a href="#growth">Growth</a>
        <a href="#backlog">Dev bottleneck</a>
        <a href="#tipping">Tipping point</a>
        <a href="#entropy">Entropy</a>
      </nav>

      <Section
        id="acceleration"
        eyebrow="Hypothesis"
        title="Technological pressure vs adaptation capacity"
        summary="Unequal exponential growth of T(t) and C(t) yields a crossing time t_c when pressure first equals capacity. The paper’s example (T0=1, C0=2, α=0.3, β=0.1) gives t_c ≈ 3.47 years—an illustration inside the model, not a crisis forecast."
        controls={
          <>
            <SliderField label="T₀" value={t0} min={0.2} max={3} step={0.05} onChange={setT0} />
            <SliderField label="C₀" value={c0} min={0.5} max={5} step={0.05} onChange={setC0} />
            <SliderField label="α (tech growth)" value={alpha} min={0.05} max={0.8} step={0.01} onChange={setAlpha} />
            <SliderField label="β (capacity growth)" value={beta} min={0.01} max={0.6} step={0.01} onChange={setBeta} />
            {acceleration.data && (
              <div className="metric-row">
                <div className="metric">
                  Crossing time{" "}
                  <strong>
                    t_c ≈ {acceleration.data.t_c.toFixed(2)} yr
                    {acceleration.data.t_c < 0 ? " (before t=0)" : ""}
                  </strong>
                </div>
              </div>
            )}
          </>
        }
        chart={
          <>
            {acceleration.error && <p className="status error">{acceleration.error}</p>}
            <ResponsiveContainer width="100%" height={280}>
              <LineChart data={accelData} margin={chartMargin}>
                <CartesianGrid strokeDasharray="3 3" stroke="#c5cbcf" />
                <XAxis dataKey="t" tick={{ fontSize: 11 }} tickFormatter={tickFmt} />
                <YAxis tick={{ fontSize: 11 }} tickFormatter={tickFmt} />
                <Tooltip formatter={(value: number) => (typeof value === "number" ? value.toFixed(3) : value)} />
                <Legend />
                <ReferenceLine y={1} stroke="#182028" strokeDasharray="4 4" />
                {acceleration.data && acceleration.data.t_c >= 0 && acceleration.data.t_c <= 8 && (
                  <ReferenceLine
                    x={acceleration.data.t_c}
                    stroke="#5c4a1f"
                    strokeDasharray="3 3"
                  />
                )}
                <Line type="monotone" dataKey="T" stroke="#0b6e4f" dot={false} strokeWidth={2} name="T(t)" />
                <Line type="monotone" dataKey="C" stroke="#1b4f72" dot={false} strokeWidth={2} name="C(t)" />
                <Line type="monotone" dataKey="R" stroke="#b3541e" dot={false} strokeWidth={2} name="R(t)" />
              </LineChart>
            </ResponsiveContainer>
          </>
        }
      />

      <Section
        id="adoption"
        eyebrow="Adoption"
        title="Capability does not guarantee effective use"
        summary="Effective adoption follows dA/dt = λ(1−A) − μA with equilibrium A* = λ/(λ+μ). Training, trust, and security constraints shape the two rates."
        controls={
          <>
            <SliderField label="A₀" value={a0} min={0} max={1} step={0.01} onChange={setA0} />
            <SliderField label="λ (adoption rate)" value={lam} min={0.05} max={1} step={0.01} onChange={setLam} />
            <SliderField label="μ (dropout rate)" value={mu} min={0.01} max={0.8} step={0.01} onChange={setMu} />
            {adoption.data && (
              <div className="metric">
                Equilibrium <strong>A* = {adoption.data.A_star.toFixed(3)}</strong>
              </div>
            )}
          </>
        }
        chart={
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={adoptData} margin={chartMargin}>
              <CartesianGrid strokeDasharray="3 3" stroke="#c5cbcf" />
              <XAxis dataKey="t" tick={{ fontSize: 11 }} tickFormatter={tickFmt} />
              <YAxis domain={[0, 1]} tick={{ fontSize: 11 }} tickFormatter={tickFmt} />
              <Tooltip formatter={(value: number) => (typeof value === "number" ? value.toFixed(3) : value)} />
              <Line type="monotone" dataKey="A" stroke="#2e6b8a" dot={false} strokeWidth={2} name="A(t)" />
            </LineChart>
          </ResponsiveContainer>
        }
      />

      <Section
        id="stress"
        eyebrow="Stress"
        title="Accumulated overload"
        summary="Linear stress dB/dt = a max(0, R−1) − bB settles at B* = a(R−1)/b when R is fixed above one—elevated stress, not automatic runaway."
        controls={
          <>
            <SliderField label="R" value={rStress} min={0.5} max={3} step={0.05} onChange={setRStress} />
            <SliderField label="a (accumulation)" value={aStress} min={0.2} max={3} step={0.05} onChange={setAStress} />
            <SliderField label="b (recovery)" value={bRate} min={0.1} max={1.5} step={0.05} onChange={setBRate} />
            {stress.data && (
              <div className="metric">
                Stationary <strong>B* = {stress.data.B_star.toFixed(3)}</strong>
              </div>
            )}
          </>
        }
        chart={
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={stressData} margin={chartMargin}>
              <CartesianGrid strokeDasharray="3 3" stroke="#c5cbcf" />
              <XAxis dataKey="t" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Line type="monotone" dataKey="B" stroke="#8b1e3f" dot={false} strokeWidth={2} name="B(t)" />
            </LineChart>
          </ResponsiveContainer>
        }
      />

      <Section
        id="growth"
        eyebrow="Growth"
        title="Exponential, super-exponential, logistic"
        summary="Positive feedback dT/dt = αT + γT² can diverge at finite t*; logistic growth saturates at K. Neither is universally predictive."
        controls={
          <>
            <SliderField label="α" value={gAlpha} min={0.05} max={0.6} step={0.01} onChange={setGAlpha} />
            <SliderField label="γ" value={gamma} min={0.01} max={0.12} step={0.005} onChange={setGamma} format={(v) => v.toFixed(3)} />
            <SliderField label="logistic r" value={logisticR} min={0.1} max={1} step={0.01} onChange={setLogisticR} />
            <SliderField label="K" value={k} min={4} max={30} step={0.5} onChange={setK} />
            {growth.data && (
              <div className="metric">
                Blow-up <strong>t* ≈ {growth.data.t_star.toFixed(2)}</strong>
              </div>
            )}
          </>
        }
        chart={
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={growthData} margin={chartMargin}>
              <CartesianGrid strokeDasharray="3 3" stroke="#c5cbcf" />
              <XAxis dataKey="t" tick={{ fontSize: 11 }} />
              <YAxis domain={[0, 20]} tick={{ fontSize: 11 }} />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="exponential" stroke="#1b4f72" dot={false} strokeWidth={2} name="Exponential" />
              <Line type="monotone" dataKey="super_exponential" stroke="#8b1e3f" dot={false} strokeWidth={2} name="Super-exp" />
              <Line type="monotone" dataKey="logistic" stroke="#0b6e4f" dot={false} strokeWidth={2} name="Logistic" />
            </LineChart>
          </ResponsiveContainer>
        }
      />

      <Section
        id="backlog"
        eyebrow="Software analogy"
        title="Generation vs validation bottleneck"
        summary="When AI raises generated work G above validation throughput V, R_dev = G/V > 1 and unvalidated backlog accumulates—an observable team-level analogy for institutional oversight lag."
        controls={
          <>
            <SliderField label="G (after switch)" value={gHigh} min={1} max={3} step={0.05} onChange={setGHigh} />
            <SliderField label="V (validation)" value={vRate} min={0.5} max={2} step={0.05} onChange={setVRate} />
          </>
        }
        chart={
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={backlogData} margin={chartMargin}>
              <CartesianGrid strokeDasharray="3 3" stroke="#c5cbcf" />
              <XAxis dataKey="t" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="G" stroke="#0b6e4f" dot={false} strokeWidth={2} />
              <Line type="monotone" dataKey="V" stroke="#1b4f72" dot={false} strokeWidth={2} />
              <Line type="monotone" dataKey="backlog" stroke="#b3541e" dot={false} strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        }
      />

      <Section
        id="tipping"
        eyebrow="Extension"
        title="Nonlinear stress & critical slowing down"
        summary="If recovery weakens with stress, b(B)=b₀/(1+B/Bc), and stress also erodes capacity, the system can become bistable. Near the fold, recovery time rises—linking to Scheffer et al. (2009) early-warning ideas."
        controls={
          <>
            <SliderField label="b₀" value={b0Rec} min={0.3} max={1.5} step={0.05} onChange={setB0Rec} />
            <SliderField label="Bc" value={bc} min={0.5} max={4} step={0.05} onChange={setBc} />
            <SliderField label="κ (capacity erosion)" value={kappa} min={0} max={0.8} step={0.01} onChange={setKappa} />
            <SliderField label="trajectory R" value={trajR} min={0.8} max={2} step={0.05} onChange={setTrajR} />
          </>
        }
        chart={
          <div style={{ display: "grid", gap: "0.5rem" }}>
            <ResponsiveContainer width="100%" height={200}>
              <LineChart data={bifData} margin={chartMargin}>
                <CartesianGrid strokeDasharray="3 3" stroke="#c5cbcf" />
                <XAxis dataKey="t" tick={{ fontSize: 11 }} label={{ value: "R", position: "insideBottom", offset: -2 }} />
                <YAxis tick={{ fontSize: 11 }} domain={[0, 25]} />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="low" stroke="#0b6e4f" dot={false} strokeWidth={2} name="Stable low" connectNulls />
                <Line type="monotone" dataKey="high" stroke="#8b1e3f" dot={false} strokeWidth={2} name="Stable high" connectNulls />
                <Line type="monotone" dataKey="unstable" stroke="#5c4a1f" dot={false} strokeWidth={2} strokeDasharray="4 4" name="Unstable" connectNulls />
              </LineChart>
            </ResponsiveContainer>
            <ResponsiveContainer width="100%" height={160}>
              <LineChart data={slowData} margin={chartMargin}>
                <CartesianGrid strokeDasharray="3 3" stroke="#c5cbcf" />
                <XAxis dataKey="t" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Line type="monotone" dataKey="tau" stroke="#b3541e" dot={false} strokeWidth={2} name="Recovery time τ" connectNulls />
              </LineChart>
            </ResponsiveContainer>
            <p className="chart-note">Top: bifurcation vs R. Bottom: critical slowing down along the low-stress branch.</p>
          </div>
        }
      />

      <Section
        id="entropy"
        eyebrow="Information"
        title="Shannon entropy of reviewer uncertainty"
        summary="H = −Σ pᵢ log₂ pᵢ measures uncertainty in a distribution—for example, a reviewer’s belief that an AI suggestion is correct vs incorrect—not truthfulness or document volume."
        controls={
          <>
            <SliderField
              label="P(correct)"
              value={pCorrect}
              min={0.01}
              max={0.99}
              step={0.01}
              onChange={setPCorrect}
            />
            {entropy.data && (
              <div className="metric">
                Entropy <strong>H = {entropy.data.H.toFixed(3)} bits</strong>
              </div>
            )}
          </>
        }
        chart={
          <div className="section-copy" style={{ padding: "1.2rem" }}>
            <p className="summary">
              At P = 0.5, uncertainty is maximal (1 bit). As confidence concentrates
              near 0 or 1, H falls toward 0. This is a diagnostic of uncertainty in
              verification—not a score of AI quality.
            </p>
            <div className="metric-row">
              <div className="metric">P(correct) = {pCorrect.toFixed(2)}</div>
              <div className="metric">P(incorrect) = {(1 - pCorrect).toFixed(2)}</div>
              <div className="metric">
                H = {entropy.data ? entropy.data.H.toFixed(3) : "…"} bits
              </div>
            </div>
          </div>
        }
      />

      <footer className="footer">
        Conceptual companion to “Artificial Intelligence Acceleration and the
        Critical Threshold of Human Civilization” · MIT License · Models are not
        forecasts.
      </footer>
    </div>
  );
}
