/**
 * src/components/common/Sidebar.tsx — Application Navigation Sidebar (Light Mode)
 * ==============================================================================
 * Clean light navigation sidebar with active route highlights.
 */

import React from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import {
  LayoutDashboard,
  Search,
  History,
  Settings,
  BookOpen,
  ChevronLeft,
  ChevronRight,
  Brain,
} from 'lucide-react';

interface NavItem {
  path: string;
  label: string;
  icon: React.ReactNode;
}

const navItems: NavItem[] = [
  { path: '/dashboard', label: 'Dashboard', icon: <LayoutDashboard size={20} /> },
  { path: '/research/new', label: 'New Research', icon: <Search size={20} /> },
  { path: '/history', label: 'History', icon: <History size={20} /> },
  { path: '/settings', label: 'Settings', icon: <Settings size={20} /> },
];

interface SidebarProps {
  collapsed: boolean;
  onToggle: () => void;
}

const Sidebar: React.FC<SidebarProps> = ({ collapsed, onToggle }) => {
  const location = useLocation();

  return (
    <aside
      className={`
        relative flex flex-col h-screen bg-white border-r border-slate-200
        transition-all duration-300 ease-in-out flex-shrink-0 z-40
        ${collapsed ? 'w-16' : 'w-60'}
      `}
    >
      {/* ─── Logo / Brand ─────────────────────────────────────────────── */}
      <div className="flex items-center gap-3 px-4 py-5 border-b border-slate-200">
        <div className="flex-shrink-0 w-8 h-8 bg-indigo-600 rounded-xl flex items-center justify-center shadow-sm">
          <Brain size={18} className="text-white" />
        </div>
        {!collapsed && (
          <div className="overflow-hidden">
            <p className="text-sm font-bold text-slate-900 leading-tight truncate">
              Research AI
            </p>
            <p className="text-xs text-slate-500 truncate">Multi-Agent System</p>
          </div>
        )}
      </div>

      {/* ─── Navigation Items ─────────────────────────────────────────── */}
      <nav className="flex-1 px-3 py-4 space-y-1.5 overflow-y-auto">
        {navItems.map((item) => {
          const isActive = location.pathname === item.path ||
            (item.path !== '/dashboard' && location.pathname.startsWith(item.path));

          return (
            <NavLink
              key={item.path}
              to={item.path}
              className={`
                flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium text-sm
                transition-all duration-200
                ${isActive
                  ? 'bg-indigo-50 text-indigo-700 font-semibold border border-indigo-200/80 shadow-sm'
                  : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
                }
              `}
              title={collapsed ? item.label : undefined}
            >
              <span className={`flex-shrink-0 ${isActive ? 'text-indigo-600' : 'text-slate-500'}`}>
                {item.icon}
              </span>
              {!collapsed && (
                <span className="truncate">{item.label}</span>
              )}
            </NavLink>
          );
        })}
      </nav>

      {/* ─── Documentation Link ───────────────────────────────────────── */}
      {!collapsed && (
        <div className="px-3 pb-2">
          <a
            href="http://localhost:8000/docs"
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center gap-3 px-3 py-2 rounded-xl text-xs font-semibold
                       text-slate-500 hover:text-slate-800 hover:bg-slate-100 
                       transition-all duration-200 border border-transparent hover:border-slate-200"
          >
            <BookOpen size={16} />
            <span>API Swagger Docs</span>
          </a>
        </div>
      )}

      {/* ─── Collapse Toggle ──────────────────────────────────────────── */}
      <button
        onClick={onToggle}
        className="flex items-center justify-center h-10 border-t border-slate-200
                   text-slate-400 hover:text-slate-700 hover:bg-slate-50
                   transition-all duration-200"
        aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
      >
        {collapsed ? <ChevronRight size={16} /> : <ChevronLeft size={16} />}
      </button>
    </aside>
  );
};

export default Sidebar;
