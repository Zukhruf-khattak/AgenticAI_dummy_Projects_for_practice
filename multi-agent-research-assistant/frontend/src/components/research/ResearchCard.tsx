/**
 * src/components/research/ResearchCard.tsx — Research Session Card (Light Mode)
 * ============================================================================
 * Displays a research session summary in the history and dashboard with crisp light styling.
 */

import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, Clock, Globe, Trash2 } from 'lucide-react';
import type { ResearchSession } from '../../types';
import StatusBadge from '../common/StatusBadge';

interface ResearchCardProps {
  session: ResearchSession;
  onDelete?: (id: string) => void;
  isSelectable?: boolean;
  isSelected?: boolean;
  onToggleSelect?: (id: string) => void;
}

const ResearchCard: React.FC<ResearchCardProps> = ({
  session,
  onDelete,
  isSelectable,
  isSelected,
  onToggleSelect,
}) => {
  const navigate = useNavigate();

  const formattedDate = new Date(session.created_at).toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });

  const handleOpen = () => {
    if (isSelectable && onToggleSelect) {
      onToggleSelect(session.id);
      return;
    }
    navigate(`/research/${session.id}`);
  };

  const handleDelete = (e: React.MouseEvent) => {
    e.stopPropagation(); // Prevent card click
    onDelete?.(session.id);
  };

  return (
    <div
      className={`bg-white border rounded-2xl p-5 cursor-pointer group transition-all duration-200 shadow-sm hover:shadow-md ${
        isSelected
          ? 'border-indigo-500 bg-indigo-50/40 ring-2 ring-indigo-500/30'
          : 'border-slate-200 hover:border-indigo-300'
      }`}
      onClick={handleOpen}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => e.key === 'Enter' && handleOpen()}
      aria-label={`Open research: ${session.query}`}
    >
      {/* ─── Header Row ─────────────────────────────────────────────── */}
      <div className="flex items-start justify-between gap-3 mb-3">
        <div className="flex items-center gap-2.5">
          {isSelectable && (
            <input
              type="checkbox"
              checked={isSelected}
              onChange={() => onToggleSelect?.(session.id)}
              onClick={(e) => e.stopPropagation()}
              className="rounded bg-white border-slate-300 text-indigo-600 focus:ring-indigo-500/20 h-4 w-4"
            />
          )}
          <StatusBadge status={session.status as any} />
        </div>
        <div className="flex items-center gap-1">
          {onDelete && (
            <button
              onClick={handleDelete}
              className="p-1.5 rounded-lg text-slate-400 hover:text-rose-600 
                         hover:bg-rose-50 transition-all duration-200 opacity-0 
                         group-hover:opacity-100"
              aria-label="Delete research session"
            >
              <Trash2 size={14} />
            </button>
          )}
          <ArrowRight
            size={16}
            className="text-slate-400 group-hover:text-indigo-600 
                       group-hover:translate-x-1 transition-all duration-200"
          />
        </div>
      </div>

      {/* ─── Query ──────────────────────────────────────────────────── */}
      <p className="text-sm font-semibold text-slate-900 line-clamp-2 mb-3 
                    group-hover:text-indigo-600 transition-colors duration-200">
        {session.query}
      </p>

      {/* ─── Progress Bar ────────────────────────────────────────────── */}
      {session.progress > 0 && session.status !== 'completed' && (
        <div className="mb-3">
          <div className="h-1.5 bg-slate-100 rounded-full overflow-hidden">
            <div
              className="h-full bg-indigo-600 rounded-full transition-all duration-500"
              style={{ width: `${session.progress}%` }}
            />
          </div>
          <p className="text-[11px] font-semibold text-indigo-600 mt-1">{session.progress}% complete</p>
        </div>
      )}

      {/* ─── Meta Row ───────────────────────────────────────────────── */}
      <div className="flex items-center gap-4 text-xs font-medium text-slate-500">
        <span className="flex items-center gap-1">
          <Clock size={12} className="text-slate-400" />
          {formattedDate}
        </span>
        {(session.sources_found || 0) > 0 && (
          <span className="flex items-center gap-1">
            <Globe size={12} className="text-slate-400" />
            {session.sources_found} sources
          </span>
        )}
      </div>
    </div>
  );
};

export default ResearchCard;
