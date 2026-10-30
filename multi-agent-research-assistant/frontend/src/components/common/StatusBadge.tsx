/**
 * src/components/common/StatusBadge.tsx — Research Status Badge (Light Mode)
 * =========================================================================
 * Displays a colored status indicator for a research session with high readability.
 */

import React from 'react';
import type { ResearchStatus } from '../../types';

interface StatusConfig {
  label: string;
  className: string;
  dotColor: string;
  animate?: boolean;
}

const STATUS_CONFIG: Record<ResearchStatus, StatusConfig> = {
  queued:        { label: 'Queued',        className: 'bg-slate-100 text-slate-700 border border-slate-300',      dotColor: 'bg-slate-500' },
  planning:      { label: 'Planning',      className: 'bg-indigo-50 text-indigo-700 border border-indigo-200',    dotColor: 'bg-indigo-600',  animate: true },
  researching:   { label: 'Researching',   className: 'bg-teal-50 text-teal-700 border border-teal-200',          dotColor: 'bg-teal-600',    animate: true },
  analyzing:     { label: 'Analyzing',     className: 'bg-amber-50 text-amber-800 border border-amber-200',       dotColor: 'bg-amber-600',   animate: true },
  fact_checking: { label: 'Fact Checking', className: 'bg-orange-50 text-orange-800 border border-orange-200',    dotColor: 'bg-orange-600',  animate: true },
  writing:       { label: 'Writing',       className: 'bg-blue-50 text-blue-700 border border-blue-200',          dotColor: 'bg-blue-600',    animate: true },
  reviewing:     { label: 'Reviewing',     className: 'bg-purple-50 text-purple-700 border border-purple-200',    dotColor: 'bg-purple-600',  animate: true },
  completed:     { label: 'Completed',     className: 'bg-emerald-50 text-emerald-700 border border-emerald-200', dotColor: 'bg-emerald-600' },
  failed:        { label: 'Failed',        className: 'bg-rose-50 text-rose-700 border border-rose-200',          dotColor: 'bg-rose-600' },
};

interface StatusBadgeProps {
  status: ResearchStatus;
  className?: string;
}

const StatusBadge: React.FC<StatusBadgeProps> = ({ status, className = '' }) => {
  const config = STATUS_CONFIG[status] || STATUS_CONFIG.queued;

  return (
    <span className={`status-badge font-semibold text-[11px] ${config.className} ${className}`}>
      <span
        className={`
          w-1.5 h-1.5 rounded-full flex-shrink-0
          ${config.dotColor}
          ${config.animate ? 'animate-pulse' : ''}
        `}
      />
      {config.label}
    </span>
  );
};

export default StatusBadge;
