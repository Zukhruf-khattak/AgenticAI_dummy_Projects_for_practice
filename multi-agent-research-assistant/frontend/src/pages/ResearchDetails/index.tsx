/**
 * src/pages/ResearchDetails/index.tsx — Research Session Detail Page (Light Mode)
 * ==============================================================================
 * Shows the live progress of an active research session, interactive agent
 * timeline, collected web/document sources, fact-checked claims, academic
 * citation formatters (APA, MLA, BibTeX), and synthesized research report.
 */

import React, { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  ArrowLeft,
  Globe,
  BarChart3,
  FileText,
  Download,
  ShieldCheck,
  CheckCircle2,
  AlertTriangle,
  ExternalLink,
  Copy,
  Check,
  Quote,
  X,
  FileCode,
} from 'lucide-react';
import type { AgentEvent } from '../../types';
import researchService from '../../services/researchService';
import AgentTimeline from '../../components/agents/AgentTimeline';
import StatusBadge from '../../components/common/StatusBadge';
import LoadingSpinner from '../../components/common/LoadingSpinner';

type Tab = 'progress' | 'sources' | 'claims' | 'report';
type CitationStyle = 'apa' | 'mla' | 'bibtex';

interface DetailedSession {
  id: string;
  query: string;
  status: string;
  progress: number;
  created_at: string;
  completed_at?: string;
  current_agent?: string;
  sources: Array<{
    title: string;
    url: string;
    domain: string;
    content?: string;
    relevance_score?: number;
    source_type?: string;
  }>;
  claims: Array<{
    id: string;
    claim: string;
    status: 'verified' | 'contradicted' | 'disputed' | 'unverified';
    confidence: 'high' | 'medium' | 'low';
    supporting_sources: string[];
    contradicting_sources: string[];
    reasoning: string;
  }>;
  report?: {
    id: string;
    title?: string;
    content: string;
    word_count?: number;
    created_at: string;
  };
}

const ResearchDetails: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [session, setSession] = useState<DetailedSession | null>(null);
  const [events, setEvents] = useState<AgentEvent[]>([]);
  const [activeTab, setActiveTab] = useState<Tab>('progress');
  const [loading, setLoading] = useState(true);
  const [copied, setCopied] = useState(false);
  const [citationModalOpen, setCitationModalOpen] = useState(false);
  const [citationStyle, setCitationStyle] = useState<CitationStyle>('apa');
  const [copiedCitation, setCopiedCitation] = useState(false);
  const eventsEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    eventsEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [events]);

  const loadSession = () => {
    if (!id) return;
    researchService.get(id)
      .then((data: any) => setSession(data))
      .catch(() => navigate('/dashboard'))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    if (!id) return;
    loadSession();

    const stream = researchService.streamEvents(
      id,
      (event: AgentEvent) => {
        setEvents(prev => [...prev, event]);
        setSession(prev => prev ? {
          ...prev,
          current_agent: event.agent,
          status: event.status === 'completed' && event.agent === 'orchestrator'
            ? 'completed'
            : prev.status,
        } : null);

        if (event.status === 'completed') {
          loadSession();
        }
      },
      (error) => {
        console.warn('SSE stream notice:', error);
      },
      () => {
        loadSession();
      }
    );

    return () => {
      stream.close();
    };
  }, [id, navigate]);

  const handleDownloadReport = () => {
    if (!session?.report?.content) return;
    const blob = new Blob([session.report.content], { type: 'text/markdown;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `research-report-${session.id.slice(0, 8)}.md`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const handleCopyReport = () => {
    if (!session?.report?.content) return;
    navigator.clipboard.writeText(session.report.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const generateCitationsText = (style: CitationStyle): string => {
    const sources = session?.sources || [];
    const year = new Date().getFullYear();

    if (style === 'apa') {
      return sources.map((s, i) =>
        `[${i + 1}] ${s.domain.toUpperCase()}. (${year}). ${s.title}. Retrieved from ${s.url}`
      ).join('\n\n');
    }

    if (style === 'mla') {
      return sources.map((s) =>
        `"${s.title}." ${s.domain}, ${year}, ${s.url}.`
      ).join('\n\n');
    }

    if (style === 'bibtex') {
      return sources.map((s, i) =>
        `@misc{source_${i + 1},\n  title = {${s.title}},\n  howpublished = {\\url{${s.url}}},\n  year = {${year}},\n  note = {Accessed: 2026}\n}`
      ).join('\n\n');
    }

    return '';
  };

  const handleCopyCitations = () => {
    const text = generateCitationsText(citationStyle);
    navigator.clipboard.writeText(text);
    setCopiedCitation(true);
    setTimeout(() => setCopiedCitation(false), 2000);
  };

  if (loading) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <LoadingSpinner size="lg" message="Loading research investigation..." />
      </div>
    );
  }

  if (!session) return null;

  const isActive = !['completed', 'failed'].includes(session.status);
  const sourcesList = session.sources || [];
  const claimsList = session.claims || [];

  return (
    <div className="flex-1 overflow-y-auto font-sans">
      <div className="max-w-5xl mx-auto px-6 py-6 space-y-6">

        {/* ─── Back Navigation ────────────────────────────────────────── */}
        <button
          onClick={() => navigate('/dashboard')}
          className="btn-ghost flex items-center gap-2 text-xs font-semibold text-slate-600 hover:text-slate-900"
        >
          <ArrowLeft size={16} />
          Back to Dashboard
        </button>

        {/* ─── Session Header Card ─────────────────────────────────────── */}
        <div className="card bg-white border border-slate-200 rounded-2xl p-6 shadow-sm">
          <div className="flex items-start justify-between gap-4 mb-4">
            <div className="flex-1">
              <StatusBadge status={session.status as any} className="mb-3" />
              <h2 className="text-xl font-bold text-slate-900 leading-snug">
                {session.query}
              </h2>
              <p className="text-xs text-slate-500 mt-2 font-medium">
                Session ID: <span className="font-mono text-slate-700">{session.id}</span> · Started {new Date(session.created_at).toLocaleTimeString()}
              </p>
            </div>
          </div>

          {/* Progress bar */}
          {isActive && (
            <div className="mt-4">
              <div className="flex justify-between text-xs text-slate-600 mb-1.5 font-semibold">
                <span className="capitalize">
                  {session.current_agent ? `Active Agent: ${session.current_agent.replace('_', ' ')}` : 'Orchestrating agents...'}
                </span>
                <span>{session.progress}%</span>
              </div>
              <div className="h-2 bg-slate-100 rounded-full overflow-hidden">
                <div
                  className="h-full bg-indigo-600 rounded-full transition-all duration-700 ease-out"
                  style={{ width: `${Math.max(session.progress || 5, 5)}%` }}
                />
              </div>
            </div>
          )}

          {/* Key Metric Stats Row */}
          <div className="grid grid-cols-3 gap-4 mt-6 pt-5 border-t border-slate-100">
            <div className="text-center bg-slate-50 rounded-xl p-3 border border-slate-200">
              <p className="text-2xl font-extrabold text-slate-900">{sourcesList.length}</p>
              <p className="text-xs font-medium text-slate-500 mt-0.5">Sources Consulted</p>
            </div>
            <div className="text-center bg-slate-50 rounded-xl p-3 border border-slate-200">
              <p className="text-2xl font-extrabold text-emerald-600">{claimsList.length || '—'}</p>
              <p className="text-xs font-medium text-slate-500 mt-0.5">Claims Verified</p>
            </div>
            <div className="text-center bg-slate-50 rounded-xl p-3 border border-slate-200">
              <p className="text-2xl font-extrabold text-indigo-600">
                {session.report?.word_count ? `${session.report.word_count}w` : (session.status === 'completed' ? 'Done' : 'In Progress')}
              </p>
              <p className="text-xs font-medium text-slate-500 mt-0.5">Report Status</p>
            </div>
          </div>
        </div>

        {/* ─── Tab Navigation ─────────────────────────────────────────── */}
        <div className="flex gap-1.5 bg-white rounded-2xl p-1.5 border border-slate-200 shadow-sm">
          {([
            { id: 'progress', label: 'Agent Activity', icon: <BarChart3 size={15} /> },
            { id: 'sources', label: `Sources (${sourcesList.length})`, icon: <Globe size={15} /> },
            { id: 'claims', label: `Verified Claims (${claimsList.length})`, icon: <ShieldCheck size={15} /> },
            { id: 'report', label: 'Synthesized Report', icon: <FileText size={15} /> },
          ] as const).map((tab) => (
            <button
              key={tab.id}
              id={`tab-${tab.id}`}
              onClick={() => setActiveTab(tab.id)}
              className={`
                flex-1 flex items-center justify-center gap-2 px-4 py-2.5 
                rounded-xl text-xs font-bold transition-all duration-200
                ${activeTab === tab.id
                  ? 'bg-indigo-50 text-indigo-700 border border-indigo-200 shadow-sm'
                  : 'text-slate-600 hover:text-slate-900 hover:bg-slate-50'
                }
              `}
            >
              {tab.icon}
              <span className="hidden sm:inline">{tab.label}</span>
            </button>
          ))}
        </div>

        {/* ─── Tab 1: Agent Activity Timeline ─────────────────────────── */}
        {activeTab === 'progress' && (
          <div className="card bg-white border border-slate-200 rounded-2xl p-6 shadow-sm">
            <h3 className="text-base font-bold text-slate-900 mb-4 flex items-center gap-2">
              <BarChart3 size={18} className="text-indigo-600" />
              Agent Workflow & Audit Trail
            </h3>
            {events.length === 0 && isActive ? (
              <LoadingSpinner message="Waiting for agent execution events..." className="py-12" />
            ) : (
              <AgentTimeline events={events} />
            )}
            <div ref={eventsEndRef} />
          </div>
        )}

        {/* ─── Tab 2: Sources Catalog ─────────────────────────────────── */}
        {activeTab === 'sources' && (
          <div className="card bg-white border border-slate-200 rounded-2xl p-6 shadow-sm space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
                <Globe size={18} className="text-indigo-600" />
                Consulted Evidence & Domain Citations ({sourcesList.length})
              </h3>
              {sourcesList.length > 0 && (
                <button
                  onClick={() => setCitationModalOpen(true)}
                  className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-bold bg-indigo-50 hover:bg-indigo-100 text-indigo-700 border border-indigo-200 shadow-sm transition-all"
                >
                  <Quote size={13} />
                  Cite Sources
                </button>
              )}
            </div>

            {sourcesList.length === 0 ? (
              <div className="text-center py-12 text-slate-500">
                <Globe size={40} className="mx-auto mb-3 text-slate-400 animate-pulse" />
                <p className="font-semibold text-slate-800">Searching and gathering sources...</p>
                <p className="text-xs mt-1 text-slate-500">Sources will populate as Researcher Agent finishes.</p>
              </div>
            ) : (
              <div className="grid gap-3">
                {sourcesList.map((src, idx) => (
                  <div key={idx} className="p-4 rounded-xl bg-slate-50 border border-slate-200 hover:border-indigo-300 transition-all">
                    <div className="flex items-start justify-between gap-3">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-1">
                          <span className="px-2.5 py-0.5 rounded text-[11px] font-bold bg-indigo-100 text-indigo-800 border border-indigo-200">
                            [{idx + 1}] {src.domain}
                          </span>
                          {src.relevance_score && (
                            <span className="text-xs text-emerald-700 font-semibold">
                              {Math.round(src.relevance_score * 100)}% relevance
                            </span>
                          )}
                        </div>
                        <h4 className="text-sm font-bold text-slate-900 hover:text-indigo-600">
                          <a href={src.url} target="_blank" rel="noopener noreferrer" className="flex items-center gap-1.5">
                            {src.title}
                            <ExternalLink size={13} className="text-slate-400" />
                          </a>
                        </h4>
                        {src.content && (
                          <p className="text-xs text-slate-600 mt-2 line-clamp-3 leading-relaxed">
                            {src.content}
                          </p>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* ─── Tab 3: Verified Claims & Fact-Check ────────────────────── */}
        {activeTab === 'claims' && (
          <div className="card bg-white border border-slate-200 rounded-2xl p-6 shadow-sm space-y-4">
            <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <ShieldCheck size={18} className="text-emerald-600" />
              Fact-Checked Claims & Cross-Verification
            </h3>
            {claimsList.length === 0 ? (
              <div className="text-center py-12 text-slate-500">
                <ShieldCheck size={40} className="mx-auto mb-3 text-slate-400 animate-pulse" />
                <p className="font-semibold text-slate-800">Cross-referencing factual claims...</p>
                <p className="text-xs mt-1 text-slate-500">Fact Checker Agent will output verification audits here.</p>
              </div>
            ) : (
              <div className="space-y-3">
                {claimsList.map((c, idx) => (
                  <div key={idx} className="p-4 rounded-xl bg-slate-50 border border-slate-200 shadow-sm">
                    <div className="flex items-start justify-between gap-3 mb-2">
                      <div className="flex items-center gap-2">
                        {c.status === 'verified' ? (
                          <span className="flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800 border border-emerald-200">
                            <CheckCircle2 size={12} /> Verified
                          </span>
                        ) : c.status === 'contradicted' ? (
                          <span className="flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-bold bg-rose-100 text-rose-800 border border-rose-200">
                            <AlertTriangle size={12} /> Contradicted
                          </span>
                        ) : (
                          <span className="flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-bold bg-amber-100 text-amber-800 border border-amber-200">
                            <AlertTriangle size={12} /> Disputed
                          </span>
                        )}
                        <span className="text-[11px] text-slate-500 font-semibold uppercase tracking-wider font-mono">
                          Confidence: {c.confidence}
                        </span>
                      </div>
                    </div>
                    <p className="text-sm font-bold text-slate-900 leading-relaxed mb-2">
                      "{c.claim}"
                    </p>
                    {c.reasoning && (
                      <p className="text-xs text-slate-600 leading-relaxed bg-white p-3 rounded-lg border border-slate-200">
                        <span className="font-bold text-slate-800">Verification Rationale:</span> {c.reasoning}
                      </p>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* ─── Tab 4: Synthesized Markdown Report ──────────────────────── */}
        {activeTab === 'report' && (
          <div className="card bg-white border border-slate-200 rounded-2xl p-6 sm:p-8 shadow-sm">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 mb-6 border-b border-slate-200">
              <div>
                <h3 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                  <FileText size={18} className="text-indigo-600" />
                  Synthesized Research Report
                </h3>
                {session.report?.word_count && (
                  <p className="text-xs text-slate-500 mt-1 font-medium">
                    {session.report.word_count} words · Publication-grade multi-source synthesis
                  </p>
                )}
              </div>
              {session.report?.content && (
                <div className="flex flex-wrap items-center gap-2">
                  <button
                    onClick={() => setCitationModalOpen(true)}
                    className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-bold bg-indigo-50 hover:bg-indigo-100 text-indigo-700 border border-indigo-200 shadow-sm transition-all"
                  >
                    <Quote size={13} />
                    Citations
                  </button>
                  <button
                    onClick={handleCopyReport}
                    className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-bold bg-slate-100 hover:bg-slate-200 text-slate-700 border border-slate-200 shadow-sm transition-all"
                  >
                    {copied ? <Check size={14} className="text-emerald-600" /> : <Copy size={14} />}
                    {copied ? 'Copied' : 'Copy'}
                  </button>
                  <button
                    onClick={handleDownloadReport}
                    className="btn-primary flex items-center gap-1.5 px-4 py-1.5 rounded-xl text-xs font-bold shadow-sm"
                  >
                    <Download size={14} />
                    Download (.md)
                  </button>
                </div>
              )}
            </div>

            {session.report?.content ? (
              <div className="prose max-w-none text-slate-800 text-sm leading-relaxed whitespace-pre-wrap font-sans">
                {session.report.content}
              </div>
            ) : isActive ? (
              <div className="text-center py-16 text-slate-500">
                <FileText size={44} className="mx-auto mb-3 text-indigo-400 animate-bounce" />
                <p className="font-bold text-slate-800 text-base">Writer Agent is synthesizing verified report...</p>
                <p className="text-xs text-slate-500 mt-1">
                  Drafting executive summary, thematic sections, citations, and quality review.
                </p>
              </div>
            ) : (
              <div className="text-center py-12 text-rose-600">
                <AlertTriangle size={36} className="mx-auto mb-2" />
                <p className="font-bold">Research session failed to complete</p>
                <p className="text-xs text-slate-500 mt-1">{session.query}</p>
              </div>
            )}
          </div>
        )}

      </div>

      {/* ─── Academic Citation Export Modal ──────────────────────────── */}
      {citationModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50 backdrop-blur-sm animate-fade-in">
          <div className="bg-white border border-slate-200 rounded-2xl w-full max-w-2xl p-6 shadow-2xl relative animate-slide-up">
            <button
              onClick={() => setCitationModalOpen(false)}
              className="absolute top-4 right-4 p-1.5 rounded-lg text-slate-400 hover:text-slate-700 hover:bg-slate-100"
            >
              <X size={18} />
            </button>

            <div className="flex items-center gap-2 mb-1">
              <Quote size={20} className="text-indigo-600" />
              <h3 className="text-lg font-bold text-slate-900">Academic Citations & Bibliography</h3>
            </div>
            <p className="text-xs text-slate-500 mb-4">
              Formatted bibliography for all sources consulted during this investigation.
            </p>

            {/* Format Picker */}
            <div className="flex gap-2 bg-slate-100 p-1.5 rounded-xl border border-slate-200 mb-4 text-xs font-bold">
              {(['apa', 'mla', 'bibtex'] as const).map((style) => (
                <button
                  key={style}
                  onClick={() => setCitationStyle(style)}
                  className={`flex-1 py-1.5 rounded-lg uppercase tracking-wider transition-all ${
                    citationStyle === style
                      ? 'bg-white text-indigo-700 shadow-sm border border-slate-200/60'
                      : 'text-slate-600 hover:text-slate-900'
                  }`}
                >
                  {style === 'apa' ? 'APA 7th' : style === 'mla' ? 'MLA 9th' : 'BibTeX (LaTeX)'}
                </button>
              ))}
            </div>

            {/* Citations Box */}
            <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 max-h-60 overflow-y-auto text-xs text-slate-800 font-mono leading-relaxed whitespace-pre-wrap">
              {generateCitationsText(citationStyle) || 'No sources available.'}
            </div>

            {/* Actions */}
            <div className="flex justify-end gap-3 mt-5">
              <button
                onClick={handleCopyCitations}
                className="btn-primary flex items-center gap-1.5 text-xs font-bold px-4 py-2 rounded-xl"
              >
                {copiedCitation ? <Check size={14} /> : <Copy size={14} />}
                {copiedCitation ? 'Copied Bibliography' : 'Copy All Citations'}
              </button>
            </div>
          </div>
        </div>
      )}

    </div>
  );
};

export default ResearchDetails;
