import { useMemo, useState } from 'react'
import type { ModelSpec, ParamValues } from '../types/api'
import { useModel } from '../hooks/useModel'
import { buildChartConfig } from '../lib/chartAdapters'
import { EquationBlock } from './EquationBlock'
import { ExplanationCard } from './ExplanationCard'
import { ModelChart } from './ModelChart'
import { ParameterPanel } from './ParameterPanel'
import { ScenarioPanel } from './ScenarioPanel'
import { SymbolGlossary } from './SymbolGlossary'
import { TeamMetricsPanel } from './TeamMetricsPanel'

interface Props {
  model: ModelSpec
}

function defaultsFrom(model: ModelSpec): ParamValues {
  return Object.fromEntries(
    (model.parameters || []).map((p) => [p.key, p.default]),
  )
}

/**
 * One educational lesson driven by the shared content registry.
 */
export function LessonSection({ model }: Props) {
  const isTeam = model.special === 'github_or_csv' || model.id === 'test_your_team'
  const [values, setValues] = useState<ParamValues>(() => defaultsFrom(model))
  const [teamData, setTeamData] = useState<Record<string, unknown> | null>(null)
  const sim = useModel(isTeam ? '' : model.id, values)

  const data = isTeam ? teamData : sim.data
  const loading = isTeam ? false : sim.loading
  const error = isTeam ? null : sim.error

  const chart = useMemo(
    () => buildChartConfig(model.chart || model.id, data),
    [model.chart, model.id, data],
  )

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

      {model.what_this_adds ? (
        <ExplanationCard title="What this adds" tone="notice">
          {model.what_this_adds}
        </ExplanationCard>
      ) : null}

      <SymbolGlossary symbols={model.symbols} />

      <EquationBlock
        latex={model.equation}
        caption="Every symbol above is defined in plain language before it appears in the equation."
      />

      <div className="lesson-grid">
        {isTeam ? (
          <TeamMetricsPanel onResult={setTeamData} />
        ) : (
          <ParameterPanel
            parameters={model.parameters}
            values={values}
            onChange={onChange}
          />
        )}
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
          ) : (
            <p className="muted">
              {isTeam
                ? 'Fetch a public repo or upload a CSV to see G, V, and backlog W.'
                : 'No chart yet.'}
            </p>
          )}
          {chart?.footer ? <p className="chart-footer">{chart.footer}</p> : null}
        </div>
      </div>

      {model.notice?.length ? (
        <ExplanationCard title="What to notice" tone="notice">
          <ul>
            {model.notice.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </ExplanationCard>
      ) : null}

      {!isTeam && model.parameters?.length ? (
        <ScenarioPanel modelId={model.id} values={values} onLoad={onLoad} />
      ) : null}
    </section>
  )
}
