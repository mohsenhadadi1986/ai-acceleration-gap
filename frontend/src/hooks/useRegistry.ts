import { useEffect, useState } from 'react'
import { api } from '../api/client'
import type { RegistryPayload } from '../types/api'

export function useRegistry() {
  const [registry, setRegistry] = useState<RegistryPayload | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let cancelled = false
    api
      .getRegistry()
      .then((data) => {
        if (!cancelled) {
          setRegistry(data)
          setLoading(false)
        }
      })
      .catch((err: unknown) => {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : 'Failed to load registry')
          setLoading(false)
        }
      })
    return () => {
      cancelled = true
    }
  }, [])

  return { registry, error, loading }
}
