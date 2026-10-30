/**
 * src/pages/History/index.tsx — Enhanced Research History Page (Light Mode)
 * ========================================================================
 * Allows searching, filtering by status (completed, in progress, failed),
 * inspecting metrics, side-by-side session comparison, and deleting research sessions.
 */

import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  History as HistoryIcon,
  Search,
  X,
  Sparkles,
  Layers,
  ArrowRight,
} from 'lucide-react';
import type { ResearchSession } from '../../types';
import researchService from '../../services/researchService';
import ResearchCard from '../../components/research/ResearchCard';
import SessionCompareModal from '../../components/research/SessionCompareModal';
import LoadingSpinner from '../../components/common/LoadingSpinner';
import EmptyState from '../../components/common/EmptyState';

type StatusFilter = 'all' | 'completed' | 'active' | 'failed';

const History: React.FC = () => {
  const navigate = useNavigate();
  const [sessions, setSessions] = useState<ResearchSession[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<StatusFilter>('all');
  
  // Comparison mode state
  const [isCompareMode, setIsCompareMode] = useState(false);
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [compareModalOpen, setCompareModalOpen] = useState(false);

  useEffect(() => {
    researchService.list()
      .then(data => setSessions(data.sessions))
      .catch(() => setSessions([]))
      .finally(() => setLoading(false));
  }, []);

  const handleDelete = async (id: string) => {
    if (!confirm('Are you sure you want to delete this research session?')) return;
    try {
      await researchService.delete(id);
      setSessions(prev => prev.filter(s => s.id !== id));
      setSelectedIds(prev => prev.filter(selectedId => selectedId !== id));
    } catch {
      alert('Failed to delete research session. Please try again.');
    }
  };

  const handleToggleSelect = (id: string) => {
    setSelectedIds(prev => {
      if (prev.includes(id)) {
        return prev.filter(item => item !== id);
      }
      if (prev.length >= 2) {
        // Keep the newest selection, replace the first
        return [prev[1], id];
      }
      return [...prev, id];
    });
  };

  const filtered = sessions.filter(s => {
    const matchesSearch = s.query.toLowerCase().includes(searchQuery.toLowerCase());
    if (!matchesSearch) return false;

    if (statusFilter === 'completed') return s.status === 'completed';
    if (statusFilter === 'active') return !['completed', 'failed'].includes(s.status);
    if (statusFilter === 'failed') return s.status === 'failed';
    return true;
  });

  const sessionA = sessions.find(s => s.id === selectedIds[0]);
  const sessionB = sessions.find(s => s.id === selectedIds[1]);

  return (
    <div className="flex-1 overflow-y-auto relative pb-20">
      <div className="max-w-4xl mx-auto px-6 py-8 space-y-6">

        {/* ─── Page Title ─────────────────────────────────────────────── */}
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-xl font-bold text-slate-900 flex items-center gap-2">
              <HistoryIcon size={20} className="text-indigo-600" />
              Research History
            </h2>
            <p className="text-xs text-slate-500 mt-1">
              Browse, analyze, and compare multi-agent research sessions and synthesized reports.
            </p>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => {
                setIsCompareMode(!isCompareMode);
                if (isCompareMode) setSelectedIds([]);
              }}
              className={`flex items-center gap-1.5 text-xs font-semibold px-3.5 py-2 rounded-xl border transition-all ${
                isCompareMode
                  ? 'bg-indigo-50 text-indigo-700 border-indigo-300'
                  : 'bg-white text-slate-700 border-slate-200 hover:bg-slate-50 shadow-sm'
              }`}
            >
              <Layers size={14} />
              {isCompareMode ? 'Exit Compare' : 'Compare'}
            </button>
            <button
              onClick={() => navigate('/dashboard')}
              className="btn-primary flex items-center gap-1.5 text-xs font-bold px-4 py-2 rounded-xl"
            >
              <Sparkles size={14} />
              New Research
            </button>
          </div>
        </div>

        {/* ─── Search & Status Filters ────────────────────────────────── */}
        <div className="flex flex-col sm:flex-row gap-3 items-stretch sm:items-center justify-between bg-white p-3 rounded-2xl border border-slate-200 shadow-sm">
          {/* Search box */}
          <div className="relative flex-1">
            <Search size={16} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400" />
            <input
              id="history-search"
              type="text"
              value={searchQuery}
              onChange={e => setSearchQuery(e.target.value)}
              placeholder="Search past research queries..."
              className="input pl-10 pr-8 h-10 w-full bg-slate-50 border-slate-200 rounded-xl text-sm focus:bg-white focus:border-indigo-600 text-slate-900"
            />
            {searchQuery && (
              <button
                onClick={() => setSearchQuery('')}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-700"
              >
                <X size={14} />
              </button>
            )}
          </div>

          {/* Status filter tabs */}
          <div className="flex items-center gap-1 bg-slate-100 p-1 rounded-xl border border-slate-200 text-xs">
            {(
              [
                { id: 'all', label: 'All' },
                { id: 'completed', label: 'Completed' },
                { id: 'active', label: 'Active' },
                { id: 'failed', label: 'Failed' },
              ] as const
            ).map(tab => (
              <button
                key={tab.id}
                onClick={() => setStatusFilter(tab.id)}
                className={`px-3 py-1.5 rounded-lg font-semibold transition-all ${
                  statusFilter === tab.id
                    ? 'bg-indigo-600 text-white shadow-sm'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>
        </div>

        {/* ─── Comparison Helper Tip ─────────────────────────────────── */}
        {isCompareMode && (
          <div className="p-3 bg-indigo-50 border border-indigo-200 rounded-xl text-xs text-indigo-900 flex items-center justify-between animate-fade-in shadow-sm">
            <span className="flex items-center gap-2 font-medium">
              <Layers size={14} className="text-indigo-600" />
              Select 2 research sessions to generate a comparative analysis matrix.
            </span>
            <span className="font-bold text-indigo-700 bg-indigo-100 px-2.5 py-0.5 rounded-md border border-indigo-200">
              {selectedIds.length} / 2 selected
            </span>
          </div>
        )}

        {/* ─── Content / Cards ────────────────────────────────────────── */}
        {loading ? (
          <LoadingSpinner className="py-16" message="Loading research archive..." />
        ) : filtered.length === 0 ? (
          <EmptyState
            icon={<HistoryIcon size={32} className="text-slate-400" />}
            title={searchQuery ? 'No matching research found' : 'No research history yet'}
            description={
              searchQuery
                ? 'Try searching with different keywords or clearing the filter.'
                : 'Launch your first multi-agent investigation from the dashboard.'
            }
            action={
              !searchQuery ? (
                <button onClick={() => navigate('/dashboard')} className="btn-primary">
                  Start Research
                </button>
              ) : undefined
            }
          />
        ) : (
          <div className="space-y-4">
            <div className="flex items-center justify-between text-xs font-semibold text-slate-500 px-1">
              <span>
                Showing {filtered.length} of {sessions.length} session{sessions.length !== 1 ? 's' : ''}
              </span>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {filtered.map(session => (
                <ResearchCard
                  key={session.id}
                  session={session}
                  onDelete={handleDelete}
                  isSelectable={isCompareMode}
                  isSelected={selectedIds.includes(session.id)}
                  onToggleSelect={handleToggleSelect}
                />
              ))}
            </div>
          </div>
        )}

      </div>

      {/* ─── Floating Compare Action Bar ─────────────────────────────── */}
      {isCompareMode && selectedIds.length === 2 && sessionA && sessionB && (
        <div className="fixed bottom-6 left-1/2 -translate-x-1/2 z-40 bg-white border border-indigo-300 rounded-2xl px-5 py-3 shadow-2xl flex items-center gap-4 animate-slide-up backdrop-blur-md">
          <div className="flex items-center gap-2">
            <Layers size={18} className="text-indigo-600" />
            <div className="text-xs">
              <span className="font-bold text-slate-900">2 Investigations Selected</span>
              <p className="text-[11px] text-slate-500 truncate max-w-xs">Ready for cross-examination</p>
            </div>
          </div>
          <button
            onClick={() => setCompareModalOpen(true)}
            className="btn-primary flex items-center gap-1.5 text-xs font-bold px-4 py-2 rounded-xl shadow-md"
          >
            Compare Now
            <ArrowRight size={14} />
          </button>
        </div>
      )}

      {/* ─── Comparison Modal ────────────────────────────────────────── */}
      {compareModalOpen && sessionA && sessionB && (
        <SessionCompareModal
          sessionA={sessionA}
          sessionB={sessionB}
          onClose={() => setCompareModalOpen(false)}
        />
      )}
    </div>
  );
};

export default History;
