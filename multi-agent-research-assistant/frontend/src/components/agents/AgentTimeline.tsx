/**
 * src/components/agents/AgentTimeline.tsx — Real-time Agent Event Timeline (Light Mode)
 * ====================================================================================
 * Displays a live timeline of agent events received via SSE with crisp light theme styling.
 */

import React from 'react';
import {
  Brain,
  Search,
  FlaskConical,
  CheckSquare,
  PenLine,
  Star,
  Info,
  AlertCircle,
  CheckCircle2,
  Loader2,
} from 'lucide-react';
import type { AgentEvent } from '../../types';

// Map agent names to display labels, icons, and light mode colors
const AGENT_CONFIG: Record<string, { label: string; icon: React.ReactNode; color: string; bg: string }> = {
  planner:       { label: 'Research Planner', icon: <Brain size={14} />,       color: 'text-indigo-600',  bg: 'bg-indigo-50 border-indigo-200' },
  researcher:    { label: 'Research Agent',   icon: <Search size={14} />,      color: 'text-teal-600',    bg: 'bg-teal-50 border-teal-200' },
  evidence_analyzer: { label: 'Evidence Analyzer',icon: <FlaskConical size={14} />,color: 'text-amber-700', bg: 'bg-amber-50 border-amber-200' },
  analyzer:      { label: 'Evidence Analyzer',icon: <FlaskConical size={14} />,color: 'text-amber-700',   bg: 'bg-amber-50 border-amber-200' },
  fact_checker:  { label: 'Fact Checker',     icon: <CheckSquare size={14} />, color: 'text-orange-700', bg: 'bg-orange-50 border-orange-200' },
  writer:        { label: 'Report Writer',    icon: <PenLine size={14} />,     color: 'text-blue-700',    bg: 'bg-blue-50 border-blue-200' },
  reviewer:      { label: 'Final Reviewer',   icon: <Star size={14} />,        color: 'text-purple-700',  bg: 'bg-purple-50 border-purple-200' },
  orchestrator:  { label: 'Orchestrator',     icon: <Brain size={14} />,       color: 'text-indigo-700',  bg: 'bg-indigo-50 border-indigo-200' },
  system:        { label: 'System',           icon: <Info size={14} />,        color: 'text-slate-600',   bg: 'bg-slate-100 border-slate-200' },
};

const STATUS_ICON: Record<string, React.ReactNode> = {
  started:   <Loader2 size={13} className="animate-spin text-indigo-600" />,
  running:   <Loader2 size={13} className="animate-spin text-indigo-600" />,
  completed: <CheckCircle2 size={14} className="text-emerald-600" />,
  failed:    <AlertCircle size={14} className="text-rose-600" />,
  info:      <Info size={14} className="text-slate-400" />,
  demo_complete: <CheckCircle2 size={14} className="text-emerald-600" />,
};

interface AgentTimelineProps {
  events: AgentEvent[];
  className?: string;
}

const AgentTimeline: React.FC<AgentTimelineProps> = ({ events, className = '' }) => {
  if (events.length === 0) {
    return (
      <div className="text-center py-8 text-slate-500 text-sm font-medium">
        Agent events will stream here as multi-agent orchestration executes...
      </div>
    );
  }

  return (
    <div className={`space-y-2.5 ${className}`}>
      {events.map((event, index) => {
        const agentKey = event.agent.toLowerCase();
        const agentConfig = AGENT_CONFIG[agentKey] || AGENT_CONFIG.system;
        const statusIcon = STATUS_ICON[event.status] || STATUS_ICON.info;
        const isLast = index === events.length - 1;

        return (
          <div key={index} className="flex items-start gap-3 p-3.5 rounded-xl bg-slate-50/80 border border-slate-200 shadow-sm relative">
            {/* Vertical connector line between events */}
            {!isLast && (
              <div className="absolute left-[26px] top-[44px] w-px h-6 bg-slate-200 -z-10" />
            )}

            {/* Agent icon */}
            <div className={`
              flex-shrink-0 w-8 h-8 rounded-xl border
              flex items-center justify-center ${agentConfig.bg} ${agentConfig.color} shadow-sm
            `}>
              {agentConfig.icon}
            </div>

            {/* Event content */}
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2 mb-0.5">
                <span className={`text-xs font-bold ${agentConfig.color}`}>
                  {agentConfig.label}
                </span>
                {statusIcon}
              </div>
              <p className="text-xs font-medium text-slate-800 leading-relaxed">{event.message}</p>
              <p className="text-[10px] font-semibold text-slate-400 mt-1">
                {new Date(event.timestamp).toLocaleTimeString()}
              </p>
            </div>
          </div>
        );
      })}
    </div>
  );
};

export default AgentTimeline;
