/** Typed API client — single place for HTTP calls. */

import { API_BASE_URL } from '../config'
import type {
  AppConfig,
  ParamValues,
  RegistryPayload,
  Scenario,
  ScenarioList,
  SimulationResponse,
} from '../types/api'

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const url = `${API_BASE_URL}${path}`
  const res = await fetch(url, {
    ...init,
    headers: {
      'Content-Type': 'application/json',
      ...(init?.headers ?? {}),
    },
  })
  if (!res.ok) {
    let detail = res.statusText
    try {
      const body = (await res.json()) as { detail?: string }
      if (body.detail) detail = body.detail
    } catch {
      /* ignore */
    }
    throw new Error(`${res.status}: ${detail}`)
  }
  if (res.status === 204) {
    return undefined as T
  }
  return (await res.json()) as T
}

export const api = {
  getConfig: () => request<AppConfig>('/config'),

  getRegistry: () => request<RegistryPayload>('/parameters'),

  simulate: (modelId: string, parameters: ParamValues) =>
    request<SimulationResponse>(`/models/${modelId}/simulate`, {
      method: 'POST',
      body: JSON.stringify({ parameters }),
    }),

  listScenarios: (modelId?: string) => {
    const q = modelId ? `?model_id=${encodeURIComponent(modelId)}` : ''
    return request<ScenarioList>(`/scenarios${q}`)
  },

  getScenario: (id: string) => request<Scenario>(`/scenarios/${id}`),

  createScenario: (payload: {
    title: string
    model_id: string
    parameters: ParamValues
    notes?: string
  }) =>
    request<Scenario>('/scenarios', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  updateScenario: (
    id: string,
    payload: Partial<{
      title: string
      model_id: string
      parameters: ParamValues
      notes: string
    }>,
  ) =>
    request<Scenario>(`/scenarios/${id}`, {
      method: 'PATCH',
      body: JSON.stringify(payload),
    }),

  deleteScenario: (id: string) =>
    request<void>(`/scenarios/${id}`, { method: 'DELETE' }),
}
