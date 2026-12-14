import type { ModelSpec } from '../types/api'
import { LessonSection } from '../components/LessonSection'
import { ExplanationCard } from '../components/ExplanationCard'
import { EquationBlock } from '../components/EquationBlock'

interface Props {
  models: ModelSpec[]
  disclaimer: string
}

export function HomePage({ models, disclaimer }: Props) {
  return (
    <>
      <section className="hero">
        <div className="hero-copy">
          <h1 className="brand-hero">AI Acceleration Gap</h1>
          <p className="hero-subhead">When technology outpaces the capacity to absorb it</p>
          <p className="lede">
            An interactive walkthrough of the Civilizational Acceleration Gap Hypothesis.
            Start with intuition, meet each symbol in plain language, then move the sliders.
          </p>
        </div>
        <div className="hero-visual" aria-hidden="true" />
      </section>

      <ExplanationCard title="Core idea" tone="default">
        Let <strong>T(t)</strong> be technological pressure and <strong>C(t)</strong> societal
        adaptation capacity. Their ratio <strong>R(t) = T(t)/C(t)</strong> is the acceleration
        gap. R = 1 is a model threshold chosen for teaching — not an empirically proven
        civilizational critical point.
      </ExplanationCard>

      <EquationBlock
        latex={String.raw`R(t)=\frac{T(t)}{C(t)}`}
        caption="Civilizational Acceleration Ratio"
      />

      <ExplanationCard title="Disclaimer" tone="disclaimer">
        {disclaimer}
      </ExplanationCard>

      {models.map((model) => (
        <LessonSection key={model.id} model={model} />
      ))}
    </>
  )
}
