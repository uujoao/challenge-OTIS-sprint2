import { Navigate, Route, Routes } from 'react-router-dom'
import { api } from './api/client.js'
import Layout from './components/Layout.jsx'
import { ErrorBox, Loading } from './components/Feedback.jsx'
import { OptionsContext } from './hooks/useOptions.js'
import { useApi } from './hooks/useApi.js'
import OccurrencesPage from './pages/OccurrencesPage.jsx'
import DispatchPage from './pages/DispatchPage.jsx'
import DashboardPage from './pages/DashboardPage.jsx'

export default function App() {
  // Listas dos formulários e filtros vêm do backend uma única vez para todas as telas
  const { data: options, error, reload } = useApi(api.getOptions, 60000)

  return (
    <Layout>
      {!options ? (
        error ? <ErrorBox message={error} onRetry={reload} /> : <Loading />
      ) : (
        <OptionsContext.Provider value={options}>
          <Routes>
            <Route path="/" element={<OccurrencesPage />} />
            <Route path="/despacho" element={<DispatchPage />} />
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </OptionsContext.Provider>
      )}
    </Layout>
  )
}
