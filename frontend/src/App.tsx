import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { Layout } from './components/layout'
import { Home } from './pages/Home'
import { DecisionView } from './pages/DecisionView'
import { CreatePossibility } from './pages/CreatePossibility'
import { Dashboards } from './pages/Dashboards'
import { SystemStatus } from './pages/SystemStatus'
import { Login } from './pages/Login'
import { AuthProvider, useAuth } from './auth/AuthContext'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: true,
      retry: false,
    },
  },
})

/**
 * Auth gate — shows Login if not authenticated.
 * Does NOT hide/disable any actions post-login.
 * All authorization is institutional (Domain layer).
 */
function AuthGate({ children }: { children: React.ReactNode }) {
  const { isAuthenticated } = useAuth()
  if (!isAuthenticated) return <Login />
  return <>{children}</>
}

function App() {
  return (
    <AuthProvider>
      <QueryClientProvider client={queryClient}>
        <BrowserRouter>
          <AuthGate>
            <Layout>
              <Routes>
                <Route path="/" element={<Home />} />
                <Route path="/create" element={<CreatePossibility />} />
                <Route path="/decision/:id" element={<DecisionView />} />
                <Route path="/dashboards" element={<Dashboards />} />
                <Route path="/status" element={<SystemStatus />} />
              </Routes>
            </Layout>
          </AuthGate>
        </BrowserRouter>
      </QueryClientProvider>
    </AuthProvider>
  )
}

export default App
