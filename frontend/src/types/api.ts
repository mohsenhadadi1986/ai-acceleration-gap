/** Types mirroring the backend parameter registry and scenario API. */

export type ParamType = 'float' | 'int'

export interface SymbolSpec {
  symbol: string
  name: string
  plain: string
  /** True the first time this symbol appears in curriculum order. */
  first_appearance?: boolean
}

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
  /** True the first time this parameter/symbol appears for the audience. */
  first_appearance?: boolean
}

export interface ModelSpec {
  id: string
  title: string
  section: string
  intuition: string
  equation: string
  notice: string[]
  symbols?: SymbolSpec[]
  parameters: ParamSpec[]
  endpoint: string
  chart?: string
  special?: string
  what_this_adds?: string
}

export interface RegistryPayload {
  version: string
  disclaimer: string
  headline_symbols?: SymbolSpec[]
  models: ModelSpec[]
}

export interface AppConfig {
  environment: string
  read_only: boolean
  allow_scenario_writes: boolean
  allow_github_live_fetch: boolean
  github_token_configured: boolean
  root_path: string
  paper_pdf_path: string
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
