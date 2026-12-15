import { useEffect, useState } from 'react'
import { Link, Outlet } from 'react-router-dom'
import type { ModelSpec } from '../types/api'
import { paperPdfHref, RESEARCH_HUB_URL } from '../config'

interface Props {
  models: ModelSpec[]
}

function navLabel(title: string): string {
  const short: Record<string, string> = {
    'The software-team bottleneck': 'Bottleneck',
    'When AI worsens overload: g > ηQ': 'g > ηQ',
    'Stress erodes validation — tipping threshold B_c': 'B_c tipping',
    'Smooth tipping & early-warning signals': 'EWS',
    'Test it on your team': 'Test team',
    'Civilizational analogy: R = T/C': 'Analogy',
    "What entropy does and doesn't tell us": 'Entropy',
  }
  return short[title] ?? title.slice(0, 18)
}

/** Site chrome: sticky top header + main outlet + footer. */
export function Layout({ models }: Props) {
  const sections = [...new Set(models.map((m) => m.section))]
  const [navOpen, setNavOpen] = useState(false)
  const pdfHref = paperPdfHref()

  // Close the mobile drawer after in-page navigation / resize to desktop
  useEffect(() => {
    const onResize = () => {
      if (window.innerWidth > 860) setNavOpen(false)
    }
    window.addEventListener('resize', onResize)
    return () => window.removeEventListener('resize', onResize)
  }, [])

  function closeNav() {
    setNavOpen(false)
  }

  return (
    <div className="app-shell">
      <header className="site-header">
        <div className="site-header__inner">
          <div className="brand-block">
            <Link to="/" className="brand" onClick={closeNav}>
              When AI Outpaces Verification
            </Link>
            <p className="tagline">
              Backlog, overload & tipping points · civilizational analogy at the end
            </p>
          </div>

          <button
            type="button"
            className="nav-toggle"
            aria-expanded={navOpen}
            aria-controls="site-nav"
            onClick={() => setNavOpen((v) => !v)}
          >
            <span className="nav-toggle__bars" aria-hidden="true" />
            <span className="nav-toggle__label">{navOpen ? 'Close' : 'Menu'}</span>
          </button>

          <nav
            id="site-nav"
            className={`site-nav${navOpen ? ' is-open' : ''}`}
            aria-label="Lesson navigation"
          >
            <Link to="/" onClick={closeNav}>
              Overview
            </Link>
            {models.map((m) => (
              <a key={m.id} href={`#${m.id}`} onClick={closeNav}>
                {navLabel(m.title)}
              </a>
            ))}
            <a href={pdfHref} onClick={closeNav}>
              Download PDF
            </a>
          </nav>
        </div>
      </header>

      <main className="site-main">
        <Outlet />
      </main>

      <footer className="site-footer">
        <p>
          Models are conceptual teaching tools, not forecasts. Based on Mohsen Haddadi&apos;s
          article{' '}
          <em>
            When AI Generates Faster Than We Can Verify: Backlog, Overload and Tipping Points
          </em>
          .{' '}
          <a href={pdfHref}>Download PDF</a>
        </p>
        <p className="muted">
          <a href={RESEARCH_HUB_URL} rel="noreferrer">
            ← Research
          </a>
          {' · '}
          Sections: {sections.join(' · ')} · MIT License ·{' '}
          <a href="https://ai-eos.it" rel="noreferrer" target="_blank">
            ai-eos.it
          </a>
        </p>
      </footer>
    </div>
  )
}
