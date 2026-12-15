import { useCallback, useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { api } from '../api/client'
import { useAppConfig } from '../hooks/useAppConfig'
import type { ParamValues, Scenario } from '../types/api'

interface Props {
  modelId: string
  values: ParamValues
  onLoad: (parameters: ParamValues) => void
}

/** Save / load parameter presets via the scenarios API (save/delete gated by config). */
export function ScenarioPanel({ modelId, values, onLoad }: Props) {
  const { config } = useAppConfig()
  const writable = config.allow_scenario_writes
  const [items, setItems] = useState<Scenario[]>([])
  const [title, setTitle] = useState('')
  const [notes, setNotes] = useState('')
  const [status, setStatus] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  const refresh = useCallback(() => {
    api
      .listScenarios(modelId)
      .then((res) => setItems(res.items))
      .catch((err: unknown) =>
        setError(err instanceof Error ? err.message : 'Failed to list scenarios'),
      )
  }, [modelId])

  useEffect(() => {
    refresh()
  }, [refresh])

  async function handleSave(e: FormEvent) {
    e.preventDefault()
    if (!writable) return
    setError(null)
    setStatus(null)
    try {
      await api.createScenario({
        title: title.trim() || `Saved ${modelId}`,
        model_id: modelId,
        parameters: values,
        notes: notes.trim() || undefined,
      })
      setTitle('')
      setNotes('')
      setStatus('Scenario saved.')
      refresh()
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Save failed')
    }
  }

  async function handleDelete(id: string, isSeed: boolean) {
    if (!writable || isSeed) return
    setError(null)
    try {
      await api.deleteScenario(id)
      setStatus('Scenario deleted.')
      refresh()
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Delete failed')
    }
  }

  return (
    <div className="scenario-panel">
      <h3>Saved scenarios</h3>
      <p className="muted">
        {writable
          ? 'Paper examples are pre-seeded. Save your own presets anonymously (no login).'
          : 'Read-only deployment: load paper presets below. Saving new scenarios is disabled.'}
      </p>

      {writable ? (
        <form className="scenario-form" onSubmit={handleSave}>
          <input
            type="text"
            placeholder="Title"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            maxLength={200}
          />
          <input
            type="text"
            placeholder="Notes (optional)"
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
            maxLength={4000}
          />
          <button type="submit">Save current parameters</button>
        </form>
      ) : null}

      {status ? <p className="status-ok">{status}</p> : null}
      {error ? <p className="status-err">{error}</p> : null}

      <ul className="scenario-list">
        {items.map((s) => (
          <li key={s.id}>
            <div>
              <strong>{s.title}</strong>
              {s.is_seed ? <span className="badge">paper</span> : null}
              {s.notes ? <p className="muted">{s.notes}</p> : null}
            </div>
            <div className="scenario-actions">
              <button type="button" onClick={() => onLoad(s.parameters as ParamValues)}>
                Load
              </button>
              {writable && !s.is_seed ? (
                <button
                  type="button"
                  className="danger"
                  onClick={() => handleDelete(s.id, s.is_seed)}
                >
                  Delete
                </button>
              ) : null}
            </div>
          </li>
        ))}
      </ul>
    </div>
  )
}
