import type { ChartSeries } from '../components/ModelChart'

export interface ChartConfig {
  data: Array<Record<string, number | null>>
  xKey: string
  xLabel: string
  yLabel: string
  series: ChartSeries[]
  footer?: string
}

const COLORS = {
  T: '#0b6e4f',
  C: '#1b4965',
  R: '#c45c26',
  A: '#3d5a80',
  B: '#9b2226',
  G: '#2a9d8f',
  V: '#e9c46a',
  U: '#e76f51',
  exp: '#264653',
  super: '#e76f51',
  log: '#2a9d8f',
  H: '#6d597a',
}

function zipSeries(
  t: number[],
  seriesMap: Record<string, Array<number | null>>,
): Array<Record<string, number | null>> {
  return t.map((ti, i) => {
    const row: Record<string, number | null> = { t: ti }
    for (const [key, values] of Object.entries(seriesMap)) {
      row[key] = values[i] ?? null
    }
    return row
  })
}

/** Map heterogeneous simulation payloads into a shared chart config. */
export function buildChartConfig(
  modelId: string,
  raw: Record<string, unknown> | null,
): ChartConfig | null {
  if (!raw) return null

  switch (modelId) {
    case 'acceleration_gap': {
      const t = raw.t as number[]
      const data = zipSeries(t, {
        T: raw.T as number[],
        C: raw.C as number[],
        R: raw.R as number[],
      })
      const t_c = raw.t_c as number | null
      return {
        data,
        xKey: 't',
        xLabel: 'time (years)',
        yLabel: 'index / ratio',
        series: [
          { key: 'T', label: 'T(t) pressure', color: COLORS.T },
          { key: 'C', label: 'C(t) capacity', color: COLORS.C },
          { key: 'R', label: 'R(t) = T/C', color: COLORS.R },
        ],
        footer:
          t_c != null
            ? `Crossing time t_c ≈ ${t_c.toFixed(2)} years (model illustration, not a forecast).`
            : 'No future crossing for these parameters.',
      }
    }
    case 'adoption': {
      const t = raw.t as number[]
      const data = zipSeries(t, { A: raw.A as number[] })
      return {
        data,
        xKey: 't',
        xLabel: 'time',
        yLabel: 'effective adoption A',
        series: [{ key: 'A', label: 'A(t)', color: COLORS.A }],
        footer: `Equilibrium A* ≈ ${(raw.A_star as number).toFixed(3)}`,
      }
    }
    case 'capacity_ai': {
      const A = raw.A as number[]
      const C = raw.C as number[]
      const R = raw.R as number[]
      const data = A.map((a, i) => ({ t: a, C: C[i], R: R[i] }))
      const point = raw.point as { C: number; R: number; A: number }
      return {
        data,
        xKey: 't',
        xLabel: 'adoption A',
        yLabel: 'C and R',
        series: [
          { key: 'C', label: 'Capacity C', color: COLORS.C },
          { key: 'R', label: 'Ratio R', color: COLORS.R },
        ],
        footer: `At A=${point.A.toFixed(2)}: C≈${point.C.toFixed(3)}, R≈${point.R.toFixed(3)}`,
      }
    }
    case 'dev_bottleneck': {
      const t = raw.t as number[]
      const data = zipSeries(t, {
        G: raw.G as number[],
        V: raw.V as number[],
        U: raw.U as number[],
      })
      return {
        data,
        xKey: 't',
        xLabel: 'time',
        yLabel: 'work / backlog',
        series: [
          { key: 'G', label: 'Generated G', color: COLORS.G },
          { key: 'V', label: 'Validated V', color: COLORS.V },
          { key: 'U', label: 'Backlog U', color: COLORS.U },
        ],
        footer: `R_dev = G/V ≈ ${(raw.R_dev as number).toFixed(2)}`,
      }
    }
    case 'stress': {
      const t = raw.t as number[]
      const data = zipSeries(t, { B: raw.B as number[] })
      return {
        data,
        xKey: 't',
        xLabel: 'time',
        yLabel: 'stress B',
        series: [{ key: 'B', label: 'B(t)', color: COLORS.B }],
        footer: `Plateau B* ≈ ${(raw.B_star as number).toFixed(3)}`,
      }
    }
    case 'nonlinear_stress': {
      const t = raw.t as number[]
      const data = zipSeries(t, { B: raw.B as number[] })
      const R_crit = raw.R_crit as number
      const eqs = raw.equilibria as number[]
      return {
        data,
        xKey: 't',
        xLabel: 'time',
        yLabel: 'stress B',
        series: [{ key: 'B', label: 'B(t) nonlinear', color: COLORS.B }],
        footer: `R_crit ≈ ${R_crit.toFixed(3)}; equilibria: ${
          eqs.length ? eqs.map((e) => e.toFixed(2)).join(', ') : 'none (runaway)'
        }`,
      }
    }
    case 'growth': {
      const t = raw.t as number[]
      const data = zipSeries(t, {
        exponential: raw.exponential as number[],
        super_exponential: raw.super_exponential as number[],
        logistic: raw.logistic as number[],
      })
      return {
        data,
        xKey: 't',
        xLabel: 'time',
        yLabel: 'T(t)',
        series: [
          { key: 'exponential', label: 'Exponential', color: COLORS.exp },
          { key: 'super_exponential', label: 'Super-exponential', color: COLORS.super },
          { key: 'logistic', label: 'Logistic', color: COLORS.log },
        ],
        footer: `Mathematical blow-up time t* ≈ ${(raw.t_star as number).toFixed(2)} (model property, not a forecast).`,
      }
    }
    case 'entropy': {
      const curve = raw.curve as { p: number[]; H: number[] }
      const data = curve.p.map((p, i) => ({ t: p, H: curve.H[i] }))
      return {
        data,
        xKey: 't',
        xLabel: 'p (probability correct)',
        yLabel: 'H (bits)',
        series: [{ key: 'H', label: 'Binary entropy H(p)', color: COLORS.H }],
        footer: `At p=${(raw.p as number).toFixed(2)}, H≈${(raw.H as number).toFixed(3)} bits`,
      }
    }
    default:
      return null
  }
}
