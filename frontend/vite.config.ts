import react from '@vitejs/plugin-react'
import { defineConfig, loadEnv } from 'vite'

// VITE_BASE_PATH: `/` locally, `/acceleration-gap/` on ai-eos.it
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  const base = env.VITE_BASE_PATH || '/'
  return {
    plugins: [react()],
    base,
    server: {
      host: true,
      port: 5173,
    },
  }
})
