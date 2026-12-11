import { BrowserRouter, HashRouter, Route, Routes, Navigate } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { AuthProvider, RequireAuth, useAuth } from '@/lib/auth'
import { ToastProvider } from '@/lib/toast'
import { AppShell } from '@/components/layout'

import { LoginPage, RegisterPage } from '@/pages/Login'
import Dashboard from '@/pages/Dashboard'
import Library from '@/pages/Library'
import Papers from '@/pages/Papers'
import SemanticSearch from '@/pages/SemanticSearch'
import Assistant from '@/pages/Assistant'
import RagWorkspace from '@/pages/RagWorkspace'
import CitationExplorer from '@/pages/CitationExplorer'
import KnowledgeGraph from '@/pages/KnowledgeGraph'
import Trends from '@/pages/Trends'
import Topics from '@/pages/Topics'
import Gaps from '@/pages/Gaps'
import Compare from '@/pages/Compare'
import LiteratureReview from '@/pages/LiteratureReview'
import Timeline from '@/pages/Timeline'
import Authors from '@/pages/Authors'
import Institutions from '@/pages/Institutions'
import Journals from '@/pages/Journals'
import VectorExplorer from '@/pages/VectorExplorer'
import Bookmarks from '@/pages/Bookmarks'
import Collections from '@/pages/Collections'
import Annotations from '@/pages/Annotations'
import Integrations from '@/pages/Integrations'
import AuditLogs from '@/pages/AuditLogs'
import Settings from '@/pages/Settings'
import AdminUsers from '@/pages/AdminUsers'
import Workspace from '@/pages/Workspace'
import NotFound from '@/pages/NotFound'

const queryClient = new QueryClient({
  defaultOptions: { queries: { retry: 1, refetchOnWindowFocus: false, staleTime: 20_000 } },
})

function Shell({ children }: { children: React.ReactNode }) {
  const { user } = useAuth()
  if (!user) return <Navigate to="/login" replace />
  return <AppShell>{children}</AppShell>
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <HashRouter>
        <AuthProvider>
          <ToastProvider>
            <Routes>
              <Route path="/login" element={<LoginPage />} />
              <Route path="/register" element={<RegisterPage />} />
              <Route path="/" element={<Shell><Dashboard /></Shell>} />
              <Route path="/library" element={<Shell><RequireAuth><Library /></RequireAuth></Shell>} />
              <Route path="/papers" element={<Shell><RequireAuth><Papers /></RequireAuth></Shell>} />
              <Route path="/search" element={<Shell><RequireAuth><SemanticSearch /></RequireAuth></Shell>} />
              <Route path="/assistant" element={<Shell><RequireAuth><Assistant /></RequireAuth></Shell>} />
              <Route path="/rag" element={<Shell><RequireAuth><RagWorkspace /></RequireAuth></Shell>} />
              <Route path="/citation" element={<Shell><RequireAuth><CitationExplorer /></RequireAuth></Shell>} />
              <Route path="/knowledge-graph" element={<Shell><RequireAuth><KnowledgeGraph /></RequireAuth></Shell>} />
              <Route path="/trends" element={<Shell><RequireAuth><Trends /></RequireAuth></Shell>} />
              <Route path="/topics" element={<Shell><RequireAuth><Topics /></RequireAuth></Shell>} />
              <Route path="/gaps" element={<Shell><RequireAuth><Gaps /></RequireAuth></Shell>} />
              <Route path="/compare" element={<Shell><RequireAuth><Compare /></RequireAuth></Shell>} />
              <Route path="/reviews" element={<Shell><RequireAuth><LiteratureReview /></RequireAuth></Shell>} />
              <Route path="/timeline" element={<Shell><RequireAuth><Timeline /></RequireAuth></Shell>} />
              <Route path="/authors" element={<Shell><RequireAuth><Authors /></RequireAuth></Shell>} />
              <Route path="/institutions" element={<Shell><RequireAuth><Institutions /></RequireAuth></Shell>} />
              <Route path="/journals" element={<Shell><RequireAuth><Journals /></RequireAuth></Shell>} />
              <Route path="/vector" element={<Shell><RequireAuth><VectorExplorer /></RequireAuth></Shell>} />
              <Route path="/bookmarks" element={<Shell><RequireAuth><Bookmarks /></RequireAuth></Shell>} />
              <Route path="/collections" element={<Shell><RequireAuth><Collections /></RequireAuth></Shell>} />
              <Route path="/annotations" element={<Shell><RequireAuth><Annotations /></RequireAuth></Shell>} />
              <Route path="/integrations" element={<Shell><RequireAuth><Integrations /></RequireAuth></Shell>} />
              <Route path="/audit" element={<Shell><RequireAuth roles={['admin']}><AuditLogs /></RequireAuth></Shell>} />
              <Route path="/settings" element={<Shell><RequireAuth><Settings /></RequireAuth></Shell>} />
              <Route path="/admin" element={<Shell><RequireAuth roles={['admin']}><AdminUsers /></RequireAuth></Shell>} />
              <Route path="/workspace" element={<Shell><RequireAuth><Workspace /></RequireAuth></Shell>} />
              <Route path="*" element={<NotFound />} />
            </Routes>
          </ToastProvider>
        </AuthProvider>
      </HashRouter>
    </QueryClientProvider>
  )
}
