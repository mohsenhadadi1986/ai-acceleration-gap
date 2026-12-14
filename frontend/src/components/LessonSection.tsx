import { useMemo, useState } from 'react'
import type { ModelSpec, ParamValues } from '../types/api'
import { useModel } from '../hooks/useModel'
import { buildChartConfig } from '../lib/chartAdapters'
import { EquationBlock } from './EquationBlock'
import { ExplanationCard } from './ExplanationCard'
import { ModelChart } from './ModelChart'
import { ParameterPanel } from './ParameterPanel'
import { ScenarioPanel } from './ScenarioPanel'

interface Props {
  model: ModelSpec
}

function defaultsFrom(model: ModelSpec): ParamValues {
  return Object.fromEntries(model.parameters.map((p) => [p.key, p.default]))
}

/**
 * One educational lesson driven entirely by the shared model registry.
 * No per-model page copies — charts adapt via chartAdapters.
 */
export function LessonSection({ model }: Props) {
  const [values, setValues] = useState<ParamValues>(() => defaultsFrom(model))
  const { data, loading, error } = useModel(model.id, values)

  const chart = useMemo(() => buildChartConfig(model.id, data), [model.id, data])

  function onChange(key: string, value: number) {
    setValues((prev) => ({ ...prev, [key]: value }))
  }

  function onLoad(parameters: ParamValues) {
    setValues({ ...defaultsFrom(model), ...parameters })
  }

  return (
    <section className="lesson-section" id={model.id}>
      <header className="lesson-header">
        <p className="eyebrow">{model.section}</p>
        <h2>{model.title}</h2>
      </header>

      <ExplanationCard>{model.intuition}</ExplanationCard>

      <EquationBlock latex={model.equation} caption="Every symbol is defined in the parameter panel." />

      <div className="lesson-grid">
        <ParameterPanel
          parameters={model.parameters}
          values={values}
          onChange={onChange}
        />
        <div className="lesson-chart-area">
          {loading && !data ? <p className="muted">Running model…</p> : null}
          {error ? <p className="status-err">{error}</p> : null}
          {chart ? (
            <ModelChart
              data={chart.data}
              xKey={chart.xKey}
              xLabel={chart.xLabel}
              yLabel={chart.yLabel}
              series={chart.series}
            />
          ) : null}
          {chart?.footer ? <p className="chart-footer">{chart.footer}</p> : null}
        </div>
      </div>

      <ExplanationCard title="What to notice" tone="notice">
        <ul>
          {model.notice.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
      </ExplanationCard>

      <ScenarioPanel modelId={model.id} values={values} onLoad={onLoad} />
    </section>
  )
}
