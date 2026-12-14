import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { Layout } from './components/Layout'
import { useRegistry } from './hooks/useRegistry'
import { HomePage } from './pages/HomePage'
import { BASE_PATH } from './config'

export default function App() {
  const { registry, error, loading } = useRegistry()

  if (loading) {
    return (
      <div className="boot-screen">
        <p>Loading educational models…</p>
      </div>
    )
  }

  if (error || !registry) {
    return (
      <div className="boot-screen">
        <p className="status-err">Could not reach the API: {error}</p>
        <p className="muted">
          Is the backend running? Try <code>http://localhost:8000/docs</code>
        </p>
      </div>
    )
  }

  return (
    <BrowserRouter basename={BASE_PATH === '/' ? undefined : BASE_PATH.replace(/\/$/, '')}>
      <Routes>
        <Route element={<Layout models={registry.models} />}>
          <Route
            path="/"
            element={
              <HomePage
                models={registry.models}
                disclaimer={registry.disclaimer}
                headlineSymbols={registry.headline_symbols}
              />
            }
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
