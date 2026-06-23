import { Routes, Route, Navigate } from 'react-router-dom'
import { Layout } from './components/Layout'
import { useAppStore } from './stores/appStore'
import ProjectsPage from './pages/ProjectsPage'
import InspirationPage from './pages/InspirationPage'
import OutlinePage from './pages/OutlinePage'
import PlanningTreePage from './pages/PlanningTreePage'
import ChapterEditorPage from './pages/ChapterEditorPage'
import SnapshotPage from './pages/SnapshotPage'
import SettingsPage from './pages/SettingsPage'

function ProjectGuard({ children }: { children: React.ReactNode }) {
  const currentProjectId = useAppStore((s) => s.currentProjectId)
  if (!currentProjectId) return <Navigate to="/" replace />
  return <>{children}</>
}

export default function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<ProjectsPage />} />
        <Route path="/inspiration" element={<ProjectGuard><InspirationPage /></ProjectGuard>} />
        <Route path="/outline" element={<ProjectGuard><OutlinePage /></ProjectGuard>} />
        <Route path="/planning" element={<ProjectGuard><PlanningTreePage /></ProjectGuard>} />
        <Route path="/chapter" element={<ProjectGuard><ChapterEditorPage /></ProjectGuard>} />
        <Route path="/snapshot" element={<ProjectGuard><SnapshotPage /></ProjectGuard>} />
        <Route path="/settings" element={<SettingsPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Layout>
  )
}
