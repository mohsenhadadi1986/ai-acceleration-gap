import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

export interface ChartSeries {
  key: string
  label: string
  color: string
}

interface Props {
  /** Rows with a shared x-key (usually `t`) plus series values. */
  data: Array<Record<string, number | null>>
  xKey?: string
  xLabel?: string
  yLabel?: string
  series: ChartSeries[]
  height?: number
}

function formatTick(value: number): string {
  if (!Number.isFinite(value)) return ''
  const abs = Math.abs(value)
  if (abs !== 0 && (abs >= 1000 || abs < 0.01)) return value.toExponential(1)
  return Number(value.toPrecision(3)).toString()
}

/** Generic multi-series line chart for educational model outputs. */
export function ModelChart({
  data,
  xKey = 't',
  xLabel = 'time',
  yLabel = 'value',
  series,
  height = 320,
}: Props) {
  if (!data.length) {
    return <div className="chart-empty">No data yet.</div>
  }

  return (
    <div className="model-chart" style={{ width: '100%', height }}>
      <ResponsiveContainer>
        <LineChart data={data} margin={{ top: 8, right: 16, left: 0, bottom: 8 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="var(--grid)" />
          <XAxis
            dataKey={xKey}
            tick={{ fill: 'var(--muted)', fontSize: 12 }}
            tickFormatter={(v: number) => formatTick(v)}
            label={{ value: xLabel, position: 'insideBottom', offset: -4, fill: 'var(--muted)' }}
            height={42}
          />
          <YAxis
            tick={{ fill: 'var(--muted)', fontSize: 12 }}
            tickFormatter={(v: number) => formatTick(v)}
            width={56}
            label={{
              value: yLabel,
              angle: -90,
              position: 'insideLeft',
              offset: 8,
              fill: 'var(--muted)',
            }}
          />
          <Tooltip
            contentStyle={{
              background: 'var(--panel)',
              border: '1px solid var(--border)',
              borderRadius: 4,
            }}
          />
          <Legend />
          {series.map((s) => (
            <Line
              key={s.key}
              type="monotone"
              dataKey={s.key}
              name={s.label}
              stroke={s.color}
              dot={false}
              strokeWidth={2}
              isAnimationActive={false}
              connectNulls={false}
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}
