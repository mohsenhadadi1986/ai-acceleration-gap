import { Link, Outlet } from 'react-router-dom'
import type { ModelSpec } from '../types/api'

interface Props {
  models: ModelSpec[]
}

export function Layout({ models }: Props) {
  const sections = [...new Set(models.map((m) => m.section))]

  return (
    <div className="app-shell">
      <header className="site-header">
        <div className="brand-block">
          <p className="brand">AI Acceleration Gap</p>
          <p className="tagline">Educational explorer · intuition before math</p>
        </div>
        <nav className="site-nav">
          <Link to="/">Overview</Link>
          {models.map((m) => (
            <a key={m.id} href={`#${m.id}`}>
              {m.title.split(' ')[0]}
            </a>
          ))}
        </nav>
      </header>

      <main>
        <Outlet />
      </main>

      <footer className="site-footer">
        <p>
          Models are conceptual teaching tools, not forecasts. Based on Mohsen Haddadi&apos;s
          article <em>Artificial Intelligence Acceleration and the Critical Threshold of Human
          Civilization</em>.
        </p>
        <p className="muted">
          Sections: {sections.join(' · ')} · MIT License ·{' '}
          <a href="https://ai-eos.it" rel="noreferrer" target="_blank">
            ai-eos.it
          </a>
        </p>
      </footer>
    </div>
  )
}
