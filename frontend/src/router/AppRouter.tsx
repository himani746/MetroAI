import { lazy, Suspense, useState } from 'react';
import { Routes, Route, useLocation } from 'react-router-dom';
import { AnimatePresence } from 'framer-motion';
import { Topbar } from '@/components/layout/Topbar';
import { Sidebar } from '@/components/layout/Sidebar';
import { PageSpinner } from '@/components/ui/Spinner';
import { ProtectedRoute } from './ProtectedRoute';
import { LoginModal } from '@/features/auth/LoginModal';
import { useWebSocket } from '@/hooks/useWebSocket';
import { useAutoForecast } from '@/hooks/useAutoForecast';

// Lazy-loaded pages
const LandingPage    = lazy(() => import('@/features/landing/LandingPage'));
const DashboardPage  = lazy(() => import('@/features/dashboard/DashboardPage'));
const AnalyticsPage  = lazy(() => import('@/features/analytics/AnalyticsPage'));
const TeamPage       = lazy(() => import('@/features/team/TeamPage'));
const AdminPage      = lazy(() => import('@/features/admin/AdminPage'));

export function AppRouter() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [loginModalOpen, setLoginModalOpen] = useState(false);
  const location = useLocation();

  // Boot WebSocket connection once at the app level
  useWebSocket(true);
  // Auto-generate today's forecast from ML model when operator/admin logs in
  useAutoForecast();

  return (
    <>
      <Topbar
        onLoginClick={() => setLoginModalOpen(true)}
        onMobileMenuToggle={() => setMobileMenuOpen(prev => !prev)}
        
      />

      <Sidebar
        mobileOpen={mobileMenuOpen}
        onMobileClose={() => setMobileMenuOpen(false)}
      />

      {/* Page content — offset for topbar + sidebar */}
      <main className="pt-14 lg:pl-52 min-h-screen">
        <Suspense fallback={<PageSpinner />}>
          <AnimatePresence mode="wait">
            <Routes location={location} key={location.pathname}>
              <Route path="/"          element={<LandingPage />} />
              <Route path="/dashboard" element={<DashboardPage />} />
              <Route path="/analytics" element={<AnalyticsPage />} />
              <Route path="/team"      element={<TeamPage />} />
              <Route
                path="/admin"
                element={
                  <ProtectedRoute requiredRole="admin">
                    <AdminPage />
                  </ProtectedRoute>
                }
              />
            </Routes>
          </AnimatePresence>
        </Suspense>
      </main>

      <LoginModal
        open={loginModalOpen}
        onClose={() => setLoginModalOpen(false)}
      />
    </>
  );
}
