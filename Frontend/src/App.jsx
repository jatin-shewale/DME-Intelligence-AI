import { lazy, Suspense } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'
import { LoaderCircle } from 'lucide-react'
import ProtectedRoute from './components/ProtectedRoute'
const DashboardLayout = lazy(() => import('./components/DashboardLayout'))
const MarketingPage = lazy(() => import('./pages/MarketingPage'))
const AuthPage = lazy(() => import('./pages/AuthPage'))
const OverviewPage = lazy(() => import('./pages/dashboard/OverviewPage'))
const DirectoryPage = lazy(() => import('./pages/dashboard/DirectoryPage'))
const CasesPage = lazy(() => import('./pages/dashboard/CasesPage'))
const DocumentsPage = lazy(() => import('./pages/dashboard/DocumentsPage'))
const PoliciesPage = lazy(() => import('./pages/dashboard/PoliciesPage'))
const ReviewsPage = lazy(() => import('./pages/dashboard/ReviewsPage'))
const EquipmentPage = lazy(() => import('./pages/dashboard/EquipmentPage'))
const IntelligencePage = lazy(() => import('./pages/dashboard/IntelligencePage'))

function RouteLoading() {
  return <div className="loading-state"><LoaderCircle className="spin" size={22} /><span>Loading workspace...</span></div>
}

export default function App() {
  return (
    <Suspense fallback={<RouteLoading />}>
      <Routes>
      <Route path="/" element={<MarketingPage />} />
      {['/features', '/how-it-works', '/security', '/about', '/contact'].map((path) => (
        <Route key={path} path={path} element={<MarketingPage />} />
      ))}
      <Route path="/login" element={<AuthPage mode="login" />} />
      <Route path="/register" element={<AuthPage mode="register" />} />
      <Route path="/forgot-password" element={<AuthPage mode="login" />} />
      <Route element={<ProtectedRoute />}>
        <Route path="/app" element={<DashboardLayout />}>
          <Route index element={<OverviewPage />} />
          <Route path="patients" element={<DirectoryPage type="patients" />} />
          <Route path="providers" element={<DirectoryPage type="providers" />} />
          <Route path="cases" element={<CasesPage />} />
          <Route path="documents" element={<DocumentsPage />} />
          <Route path="equipment" element={<EquipmentPage />} />
          <Route path="policies" element={<PoliciesPage />} />
          <Route path="reviews" element={<ReviewsPage />} />
          <Route path="ai-processing" element={<IntelligencePage module="ai-processing" />} />
          <Route path="clinical-evidence" element={<IntelligencePage module="clinical-evidence" />} />
          <Route path="workflows" element={<IntelligencePage module="workflows" />} />
          <Route path="reports" element={<IntelligencePage module="reports" />} />
          <Route path="analytics" element={<IntelligencePage module="analytics" />} />
          <Route path="audit" element={<IntelligencePage module="audit" />} />
          <Route path="settings" element={<IntelligencePage module="settings" />} />
          <Route path="integrations" element={<IntelligencePage module="integrations" />} />
        </Route>
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  )
}
