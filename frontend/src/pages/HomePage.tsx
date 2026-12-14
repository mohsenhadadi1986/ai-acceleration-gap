import type { ModelSpec, SymbolSpec } from '../types/api'
import { LessonSection } from '../components/LessonSection'
import { ExplanationCard } from '../components/ExplanationCard'
import { EquationBlock } from '../components/EquationBlock'
import { SymbolGlossary } from '../components/SymbolGlossary'
import { paperPdfHref } from '../config'

interface Props {
  models: ModelSpec[]
  disclaimer: string
  headlineSymbols?: SymbolSpec[]
}

export function HomePage({ models, disclaimer, headlineSymbols }: Props) {
  return (
    <>
      <section className="hero">
        <div className="hero-copy">
          <h1 className="brand-hero">When AI Generates Faster Than We Can Verify</h1>
          <p className="hero-subhead">
            Backlog, overload and tipping points — with a closing civilizational analogy
          </p>
          <p className="lede">
            Start with pull-request generation vs validation, learn when AI worsens
            overload (<em>g &gt; ηQ</em>), explore a derived stress threshold on{' '}
            <em>R_dev</em>, then test the ideas on a public repository.
          </p>
          <p className="hero-cta">
            <a className="cta-link" href={paperPdfHref()}>
              Download PDF
            </a>
          </p>
        </div>
        <div className="hero-visual" aria-hidden="true" />
      </section>

      <ExplanationCard title="Storyline" tone="default">
        Gap problem → software-team model → tipping point → how to test with PR and
        deployment data. The civilizational ratio <strong>R = T/C</strong> appears only
        as a closing analogy; the operational core is <strong>G</strong>, <strong>V</strong>,
        and backlog <strong>W</strong> in the same units.
      </ExplanationCard>

      <SymbolGlossary
        symbols={headlineSymbols}
        title="Before the headline equation"
        firstOnly={false}
      />

      <EquationBlock
        latex={String.raw`\frac{d}{dA}\Bigl(\frac{G}{V}\Bigr)>0 \iff g>\eta Q`}
        caption="Headline result: AI worsens overload iff generation boost beats quality-weighted verification"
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
