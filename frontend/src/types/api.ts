/** Types mirroring the backend parameter registry and scenario API. */

export type ParamType = 'float' | 'int'

export interface ParamSpec {
  key: string
  label: string
  symbol: string
  description: string
  type: ParamType
  default: number
  min: number
  max: number
  step: number
  unit?: string
}

export interface ModelSpec {
  id: string
  title: string
  section: string
  intuition: string
  equation: string
  notice: string[]
  parameters: ParamSpec[]
  endpoint: string
  chart?: string
  special?: string
  what_this_adds?: string
}

export interface RegistryPayload {
  version: string
  disclaimer: string
  models: ModelSpec[]
}

export interface SimulationResponse {
  model_id: string
  result: Record<string, unknown>
  disclaimer: string
}

export interface Scenario {
  id: string
  title: string
  model_id: string
  parameters: Record<string, number>
  notes: string | null
  is_seed: boolean
  created_at: string
  updated_at: string
}

export interface ScenarioList {
  items: Scenario[]
  total: number
}

export type ParamValues = Record<string, number>
