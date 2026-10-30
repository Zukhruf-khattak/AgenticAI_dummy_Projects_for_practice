/**
 * src/App.tsx — Application Root Component
 * ==========================================
 * Sets up React Router, AuthProvider, and the main layout.
 */

import React, { useState, useEffect } from 'react';
import { Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import Sidebar from './components/common/Sidebar';
import Header from './components/common/Header';
import Dashboard from './pages/Dashboard';
import ResearchDetails from './pages/ResearchDetails';
import History from './pages/History';
import Settings from './pages/Settings';

const PAGE_META: Record<string, { title: string; subtitle?: string }> = {
  '/dashboard':    { title: 'Dashboard', subtitle: 'Autonomous Multi-Agent Research' },
  '/research/new': { title: 'New Research', subtitle: 'Start an investigation' },
  '/history':      { title: 'Research Archive', subtitle: 'All past sessions & reports' },
  '/settings':     { title: 'Settings', subtitle: 'Engine & Model Preferences' },
};

function getPageMeta(pathname: string) {
  if (pathname.startsWith('/research/') && pathname !== '/research/new') {
    return { title: 'Research Session', subtitle: 'Live Multi-Agent Workflow' };
  }
  return PAGE_META[pathname] || { title: 'Research AI' };
}

const App: React.FC = () => {
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [apiHealthy, setApiHealthy] = useState<boolean | undefined>(undefined);
  const location = useLocation();

  const pageMeta = getPageMeta(location.pathname);

  // Health check — verify backend connectivity on load
  useEffect(() => {
    const checkHealth = async () => {
      try {
        const response = await fetch(
          `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/api/v1/health`
        );
        setApiHealthy(response.ok);
      } catch {
        setApiHealthy(false);
      }
    };

    checkHealth();
    const interval = setInterval(checkHealth, 30000);
    return () => clearInterval(interval);
  }, []);

  return (
    <AuthProvider>
      <div className="flex h-screen overflow-hidden bg-slate-50 text-slate-900 font-sans">
        {/* ─── Sidebar ────────────────────────────────────────────────────── */}
        <Sidebar
          collapsed={sidebarCollapsed}
          onToggle={() => setSidebarCollapsed(c => !c)}
        />

        {/* ─── Main Content Area ──────────────────────────────────────────── */}
        <div className="flex-1 flex flex-col overflow-hidden">
          <Header
            title={pageMeta.title}
            subtitle={pageMeta.subtitle}
            apiHealthy={apiHealthy}
          />

          {/* ─── Route Content ──────────────────────────────────────────── */}
          <main className="flex-1 overflow-hidden flex flex-col">
            <Routes>
              <Route path="/" element={<Navigate to="/dashboard" replace />} />
              <Route path="/dashboard" element={<Dashboard />} />
              <Route path="/research/:id" element={<ResearchDetails />} />
              <Route path="/history" element={<History />} />
              <Route path="/settings" element={<Settings />} />
              <Route path="*" element={<Navigate to="/dashboard" replace />} />
            </Routes>
          </main>
        </div>
      </div>
    </AuthProvider>
  );
};

export default App;
