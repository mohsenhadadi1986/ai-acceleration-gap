/** Runtime/build configuration for local Docker and ai-eos.it deployment. */

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, '') ||
  'http://localhost:8000/api/v1'

export const BASE_PATH = import.meta.env.VITE_BASE_PATH || '/'
