import { useState } from 'react'
import type { FormEvent } from 'react'
import { API_BASE_URL } from '../config'
import { useAppConfig } from '../hooks/useAppConfig'

interface Props {
  onResult: (data: Record<string, unknown>) => void
}

/** Fetch GitHub PR metrics, CSV, or committed snapshot for the team lesson. */
export function TeamMetricsPanel({ onResult }: Props) {
  const { config } = useAppConfig()
  const liveOk = config.allow_github_live_fetch
  const [owner, setOwner] = useState('fastapi')
  const [repo, setRepo] = useState('fastapi')
  const [status, setStatus] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [estimateNote, setEstimateNote] = useState<string | null>(null)

  function applyResult(body: Record<string, unknown>, label: string) {
    onResult(body)
    setStatus(label)
    const est = body.g_etaQ_estimate as
      | { worked_example?: string; caveats?: string[]; error?: string }
      | undefined
    if (est?.worked_example) {
      setEstimateNote(
        `${est.worked_example} — ${(est.caveats || []).slice(0, 2).join(' ')}`,
      )
    } else if (est?.error) {
      setEstimateNote(`Estimator: ${est.error}`)
    } else {
      setEstimateNote(null)
    }
  }

  async function loadGithub(e: FormEvent) {
    e.preventDefault()
    setLoading(true)
    setError(null)
    setStatus(null)
    try {
      const url = `${API_BASE_URL}/github/pr-metrics?owner=${encodeURIComponent(owner)}&repo=${encodeURIComponent(repo)}`
      const res = await fetch(url)
      const body = await res.json()
      if (!res.ok) throw new Error(body.detail || res.statusText)
      applyResult(
        body,
        `Loaded ${body.weeks?.length ?? 0} weeks from ${owner}/${repo}`,
      )
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Fetch failed')
    } finally {
      setLoading(false)
    }
  }

  async function loadSnapshot() {
    setLoading(true)
    setError(null)
    setStatus(null)
    try {
      const res = await fetch(`${API_BASE_URL}/github/example-snapshot`)
      const body = await res.json()
      if (!res.ok) throw new Error(body.detail || res.statusText)
      applyResult(
        body,
        `Loaded committed fastapi/fastapi snapshot (${body.weeks?.length ?? 0} weeks)`,
      )
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Snapshot load failed')
    } finally {
      setLoading(false)
    }
  }

  async function loadCsv(file: File) {
    setLoading(true)
    setError(null)
    setStatus(null)
    try {
      const form = new FormData()
      form.append('file', file)
      const res = await fetch(`${API_BASE_URL}/github/csv-file`, {
        method: 'POST',
        body: form,
      })
      const body = await res.json()
      if (!res.ok) throw new Error(body.detail || res.statusText)
      applyResult(body, `Loaded CSV (${body.weeks?.length ?? 0} weeks)`)
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Upload failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="scenario-panel">
      <h3>Load team telemetry</h3>
      <p className="muted">
        Public GitHub repo (opened≈G, merged≈V <em>throughput</em>) or CSV with{' '}
        <code>week,opened,merged</code>. Optional columns:{' '}
        <code>open_backlog</code>, <code>median_merge_hours</code>,{' '}
        <code>reopened</code>, <code>adoption</code>. Prefer W = open PRs awaiting
        review. Optional <code>GITHUB_TOKEN</code> raises rate limits.
      </p>
      {liveOk ? (
        <form className="scenario-form" onSubmit={loadGithub}>
          <input
            value={owner}
            onChange={(e) => setOwner(e.target.value)}
            placeholder="owner"
            aria-label="GitHub owner"
          />
          <input
            value={repo}
            onChange={(e) => setRepo(e.target.value)}
            placeholder="repo"
            aria-label="GitHub repo"
          />
          <button type="submit" disabled={loading}>
            {loading ? 'Loading…' : 'Fetch PR metrics'}
          </button>
        </form>
      ) : (
        <p className="muted">
          Live GitHub fetch is disabled here — use the snapshot or CSV upload.
        </p>
      )}
      <button
        type="button"
        className="scenario-form"
        style={{ width: '100%', marginBottom: '0.75rem' }}
        onClick={() => void loadSnapshot()}
        disabled={loading}
      >
        Load fastapi/fastapi snapshot (offline)
      </button>
      <label className="parameter-slider">
        <span className="parameter-slider__label">Or upload CSV</span>
        <input
          type="file"
          accept=".csv,text/csv"
          onChange={(e) => {
            const f = e.target.files?.[0]
            if (f) void loadCsv(f)
          }}
        />
      </label>
      {status ? <p className="status-ok">{status}</p> : null}
      {estimateNote ? <p className="muted">{estimateNote}</p> : null}
      {error ? <p className="status-err">{error}</p> : null}
    </div>
  )
}
