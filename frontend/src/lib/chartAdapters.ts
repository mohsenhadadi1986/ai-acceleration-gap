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
  W: '#e76f51',
  H: '#6d597a',
  var: '#264653',
  acf: '#6a4c93',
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
    case 'team_bottleneck':
    case 'dev_bottleneck': {
      const t = raw.t as number[]
      const data = zipSeries(t, {
        G: raw.G as number[],
        V: raw.V as number[],
        W: (raw.W as number[]) || (raw.U as number[]),
      })
      return {
        data,
        xKey: 't',
        xLabel: 'time',
        yLabel: 'work / backlog',
        series: [
          { key: 'G', label: 'Generated G', color: COLORS.G },
          { key: 'V', label: 'Validated V', color: COLORS.V },
          { key: 'W', label: 'Backlog W', color: COLORS.W },
        ],
        footer: `R_dev = G/V ≈ ${(raw.R_dev as number).toFixed(2)}`,
      }
    }
    case 'adoption_overload': {
      const A = raw.A as number[]
      const data = A.map((a, i) => ({
        t: a,
        R_dev: (raw.R_dev as number[])[i],
        G: (raw.G as number[])[i],
        V: (raw.V as number[])[i],
      }))
      const worsens = raw.worsens as boolean
      const delta = raw.delta as number
      return {
        data,
        xKey: 't',
        xLabel: 'adoption A',
        yLabel: 'R_dev = G/V',
        series: [
          { key: 'R_dev', label: 'R_dev(A)', color: COLORS.R },
          { key: 'G', label: 'G(A)', color: COLORS.G },
          { key: 'V', label: 'V(A)', color: COLORS.V },
        ],
        footer: `g − ηQ = ${delta.toFixed(3)} → AI ${worsens ? 'worsens' : 'eases'} overload as A rises`,
      }
    }
    case 'erosion_tipping': {
      const t = raw.t as number[]
      const data = zipSeries(t, { B: raw.B as number[] })
      const outcome = raw.outcome as { outcome: string; B_c: number }
      return {
        data,
        xKey: 't',
        xLabel: 'time',
        yLabel: 'stress B',
        series: [{ key: 'B', label: 'B(t)', color: COLORS.B }],
        footer: `B_c ≈ ${Number(raw.B_c).toFixed(3)} · outcome: ${outcome.outcome}`,
      }
    }
    case 'smooth_ews': {
      const ews = raw.ews as {
        t: number[]
        B: number[]
        variance: Array<number | null>
        acf1: Array<number | null>
      }
      const data = ews.t.map((ti, i) => ({
        t: ti,
        B: ews.B[i],
        variance: ews.variance[i],
        acf1: ews.acf1[i],
      }))
      return {
        data,
        xKey: 't',
        xLabel: 'time (R_dev0 ramping)',
        yLabel: 'B / EWS',
        series: [
          { key: 'B', label: 'B(t) noisy', color: COLORS.B },
          { key: 'variance', label: 'rolling var', color: COLORS.var },
          { key: 'acf1', label: 'lag-1 ACF', color: COLORS.acf },
        ],
        footer: 'Early-warning demo: variance & autocorrelation often rise before a tip.',
      }
    }
    case 'acceleration_gap_analogy':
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
          { key: 'T', label: 'T(t)', color: COLORS.T },
          { key: 'C', label: 'C(t)', color: COLORS.C },
          { key: 'R', label: 'R(t)', color: COLORS.R },
        ],
        footer:
          t_c != null
            ? `Analogy only: t_c ≈ ${t_c.toFixed(2)} yr (not a forecast).`
            : 'No future crossing for these parameters.',
      }
    }
    case 'entropy_myths':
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
    case 'test_your_team': {
      const weeks = raw.weeks as string[]
      if (!weeks?.length) return null
      const lat = (raw.median_merge_hours as Array<number | null> | undefined) || []
      const data = weeks.map((_w, i) => ({
        t: i,
        G: (raw.G as number[])[i],
        V: (raw.V as number[])[i],
        W: (raw.W as number[])[i],
        latency: lat[i] ?? null,
      }))
      const est = raw.g_etaQ_estimate as
        | { worked_example?: string; error?: string }
        | undefined
      const series: ChartSeries[] = [
        { key: 'G', label: 'Opened≈G', color: COLORS.G },
        { key: 'V', label: 'Merged≈V (throughput)', color: COLORS.V },
        { key: 'W', label: 'Backlog W', color: COLORS.W },
      ]
      if (lat.some((v) => v != null)) {
        series.push({
          key: 'latency',
          label: 'Median merge hours',
          color: COLORS.acf,
        })
      }
      return {
        data,
        xKey: 't',
        xLabel: 'week index',
        yLabel: 'PRs / hours',
        series,
        footer:
          est?.worked_example ||
          est?.error ||
          (raw.disclaimer as string) ||
          undefined,
      }
    }
    default:
      return null
  }
}
