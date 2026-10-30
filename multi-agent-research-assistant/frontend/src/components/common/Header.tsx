/**
 * src/components/common/Header.tsx — Top Application Header (Light Mode)
 * ======================================================================
 * Shows page titles, live backend connectivity, user profile controls,
 * and triggers the authentication modal dialog.
 */

import React, { useState } from 'react';
import { User, Wifi, WifiOff, LogOut, LogIn, ChevronDown } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import AuthModal from './AuthModal';

interface HeaderProps {
  title: string;
  subtitle?: string;
  apiHealthy?: boolean;
}

const Header: React.FC<HeaderProps> = ({ title, subtitle, apiHealthy }) => {
  const { user, isAuthenticated, logout } = useAuth();
  const [authModalOpen, setAuthModalOpen] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);

  return (
    <>
      <header className="flex items-center justify-between px-6 py-4 border-b border-slate-200 bg-white/90 backdrop-blur sticky top-0 z-30 shadow-sm">
        {/* ─── Page Title ───────────────────────────────────────────────── */}
        <div>
          <h1 className="text-lg font-bold text-slate-900 leading-tight">{title}</h1>
          {subtitle && (
            <p className="text-xs text-slate-500 mt-0.5">{subtitle}</p>
          )}
        </div>

        {/* ─── Right Actions ────────────────────────────────────────────── */}
        <div className="flex items-center gap-3">
          {/* API connectivity indicator */}
          {apiHealthy !== undefined && (
            <div
              className={`flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold border ${
                apiHealthy
                  ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                  : 'bg-rose-50 text-rose-700 border-rose-200'
              }`}
              title={apiHealthy ? 'FastAPI Backend Online' : 'Backend Disconnected'}
            >
              {apiHealthy ? (
                <>
                  <Wifi size={12} className="text-emerald-600" /> <span className="hidden sm:inline">Online</span>
                </>
              ) : (
                <>
                  <WifiOff size={12} className="text-rose-600" /> <span className="hidden sm:inline">Offline</span>
                </>
              )}
            </div>
          )}

          {/* User Account Controls */}
          {isAuthenticated ? (
            <div className="relative">
              <button
                onClick={() => setMenuOpen(!menuOpen)}
                className="flex items-center gap-2 px-3 py-1.5 rounded-xl bg-slate-100 hover:bg-slate-200 border border-slate-200 text-xs font-semibold text-slate-800 transition-all"
              >
                <div className="w-5 h-5 rounded-full bg-indigo-600 flex items-center justify-center text-[10px] text-white uppercase font-bold">
                  {(user?.full_name || user?.email || 'U')[0]}
                </div>
                <span className="hidden sm:block max-w-[120px] truncate">
                  {user?.full_name || user?.email || 'Researcher'}
                </span>
                <ChevronDown size={13} className="text-slate-500" />
              </button>

              {menuOpen && (
                <div className="absolute right-0 mt-2 w-48 bg-white border border-slate-200 rounded-xl shadow-xl p-1.5 z-50 animate-fade-in">
                  <div className="px-3 py-2 border-b border-slate-100 mb-1">
                    <p className="text-xs font-bold text-slate-900 truncate">{user?.full_name || 'Researcher'}</p>
                    <p className="text-[11px] text-slate-500 truncate">{user?.email}</p>
                  </div>
                  <button
                    onClick={() => { logout(); setMenuOpen(false); }}
                    className="w-full flex items-center gap-2 px-3 py-2 text-xs text-rose-600 hover:bg-rose-50 rounded-lg font-medium transition-all"
                  >
                    <LogOut size={14} />
                    Sign Out
                  </button>
                </div>
              )}
            </div>
          ) : (
            <button
              onClick={() => setAuthModalOpen(true)}
              className="flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-xs font-bold text-white shadow-sm transition-all"
            >
              <LogIn size={14} />
              Sign In
            </button>
          )}
        </div>
      </header>

      {/* Auth Dialog */}
      <AuthModal isOpen={authModalOpen} onClose={() => setAuthModalOpen(false)} />
    </>
  );
};

export default Header;
