import { useEffect, useState } from 'react'
import { api } from '../api/client'
import type { AppConfig } from '../types/api'

const FALLBACK: AppConfig = {
  environment: 'development',
  read_only: false,
  allow_scenario_writes: true,
  allow_github_live_fetch: true,
  github_token_configured: false,
  root_path: '',
  paper_pdf_path: 'paper/When_AI_Generates_Faster_Than_We_Can_Verify.pdf',
}

/** Load public /config flags (read-only, GitHub gates). */
export function useAppConfig() {
  const [config, setConfig] = useState<AppConfig>(FALLBACK)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let cancelled = false
    api
      .getConfig()
      .then((cfg) => {
        if (!cancelled) setConfig(cfg)
      })
      .catch(() => {
        /* keep fallback — local/dev still writable */
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })
    return () => {
      cancelled = true
    }
  }, [])

  return { config, loading }
}
