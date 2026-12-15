/** Runtime/build configuration for local Docker and ai-eos.it deployment. */

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, '') ||
  'http://localhost:8000/api/v1'

export const BASE_PATH = import.meta.env.VITE_BASE_PATH || '/'

/** Absolute path to the educational PDF under the site base. */
export function paperPdfHref(): string {
  const base = BASE_PATH.endsWith('/') ? BASE_PATH : `${BASE_PATH}/`
  return `${base}paper/When_AI_Generates_Faster_Than_We_Can_Verify.pdf`
}

export const RESEARCH_HUB_URL = 'https://ai-eos.it/research'
