import { useEffect, useState } from 'react'
import { api } from '../api/client'
import type { ParamValues } from '../types/api'
import { useDebouncedValue } from './useDebouncedValue'

interface UseModelState {
  data: Record<string, unknown> | null
  loading: boolean
  error: string | null
}

/** Fetch simulation results whenever debounced parameters change. */
export function useModel(modelId: string, parameters: ParamValues): UseModelState {
  const debounced = useDebouncedValue(parameters, 220)
  const [state, setState] = useState<UseModelState>({
    data: null,
    loading: Boolean(modelId),
    error: null,
  })

  useEffect(() => {
    if (!modelId) {
      setState({ data: null, loading: false, error: null })
      return
    }
    let cancelled = false
    setState((s) => ({ ...s, loading: true, error: null }))
    api
      .simulate(modelId, debounced)
      .then((res) => {
        if (!cancelled) {
          setState({ data: res.result, loading: false, error: null })
        }
      })
      .catch((err: unknown) => {
        if (!cancelled) {
          setState({
            data: null,
            loading: false,
            error: err instanceof Error ? err.message : 'Simulation failed',
          })
        }
      })
    return () => {
      cancelled = true
    }
  }, [modelId, debounced])

  return state
}
