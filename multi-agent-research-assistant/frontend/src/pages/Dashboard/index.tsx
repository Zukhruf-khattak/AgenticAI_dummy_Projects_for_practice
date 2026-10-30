/**
 * src/pages/Dashboard/index.tsx — Main Dashboard Page (Light Mode)
 * ===============================================================
 * The landing page after login:
 * - Interactive multi-agent research launcher with document attachment (RAG)
 * - Research depth selection (quick, standard, deep)
 * - Statistics cards
 * - Recent research sessions
 * - How It Works workflow guide
 */

import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Search,
  Sparkles,
  TrendingUp,
  CheckCircle,
  ArrowRight,
  BookOpen,
  Zap,
  Globe,
  Upload,
  FileText,
  X,
  Layers,
} from 'lucide-react';
import type { ResearchSession } from '../../types';
import researchService from '../../services/researchService';
import apiClient from '../../services/api/client';
import ResearchCard from '../../components/research/ResearchCard';
import LoadingSpinner from '../../components/common/LoadingSpinner';

const EXAMPLE_QUERIES = [
  "Compare AI adoption in software engineering in Pakistan and India",
  "Analyze the growth of remote work in tech companies post-2023",
  "Research the impact of LLMs on software developer productivity",
  "Compare LangChain, LangGraph, and other agent frameworks",
];

const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const [query, setQuery] = useState('');
  const [depth, setDepth] = useState<'quick' | 'standard' | 'deep'>('standard');
  const [recentSessions, setRecentSessions] = useState<ResearchSession[]>([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [placeholderIndex, setPlaceholderIndex] = useState(0);

  // Document RAG attachment states
  const [attachedDoc, setAttachedDoc] = useState<{ id: string; name: string } | null>(null);
  const [uploadingDoc, setUploadingDoc] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    const interval = setInterval(() => {
      setPlaceholderIndex(i => (i + 1) % EXAMPLE_QUERIES.length);
    }, 3500);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    researchService.list()
      .then(data => setRecentSessions(data.sessions.slice(0, 4)))
      .catch(() => setRecentSessions([]))
      .finally(() => setLoading(false));
  }, []);

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploadingDoc(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await apiClient.post('/documents/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setAttachedDoc({ id: response.data.id, name: response.data.filename });
    } catch (err) {
      console.error('Document upload failed:', err);
      alert('Failed to upload document for RAG.');
    } finally {
      setUploadingDoc(false);
    }
  };

  const handleStartResearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim() || query.trim().length < 10) return;

    setSubmitting(true);
    try {
      const session = await researchService.create({
        query: query.trim(),
        depth: depth,
        document_ids: attachedDoc ? [attachedDoc.id] : [],
      });
      navigate(`/research/${session.id}`);
    } catch (err) {
      console.error('Failed to start research:', err);
      setSubmitting(false);
    }
  };

  const handleExampleClick = (example: string) => {
    setQuery(example);
  };

  const stats = [
    { label: 'Total Investigations', value: recentSessions.length, icon: <BookOpen size={20} />, color: 'text-indigo-600', bg: 'bg-indigo-50' },
    { label: 'Completed', value: recentSessions.filter(s => s.status === 'completed').length, icon: <CheckCircle size={20} />, color: 'text-emerald-600', bg: 'bg-emerald-50' },
    { label: 'In Progress', value: recentSessions.filter(s => !['completed','failed'].includes(s.status)).length, icon: <Zap size={20} />, color: 'text-amber-600', bg: 'bg-amber-50' },
    { label: 'Sources Indexed', value: recentSessions.reduce((sum, s) => sum + (s.sources_found || 0), 0), icon: <Globe size={20} />, color: 'text-teal-600', bg: 'bg-teal-50' },
  ];

  return (
    <div className="flex-1 overflow-y-auto">
      <div className="max-w-5xl mx-auto px-6 py-8 space-y-8">

        {/* ─── Hero / Search Section ──────────────────────────────────── */}
        <div className="card bg-white border border-slate-200/90 rounded-2xl p-6 sm:p-8 shadow-sm relative overflow-hidden">
          <div className="absolute inset-0 bg-gradient-to-br from-indigo-50/70 via-white to-purple-50/40 pointer-events-none" />
          
          <div className="relative">
            <div className="flex items-center gap-2 mb-2">
              <Sparkles size={18} className="text-indigo-600" />
              <span className="text-xs font-bold uppercase tracking-wide text-indigo-700">
                Multi-Agent Autonomous Research Platform
              </span>
            </div>
            
            <h2 className="text-2xl sm:text-3xl font-bold text-slate-900 mb-1.5 tracking-tight">
              What topic would you like to investigate?
            </h2>
            <p className="text-slate-600 mb-6 text-sm">
              Coordinated AI agents plan, search live sources, fact-check claims, and author an executive cited report.
            </p>

            {/* Search form */}
            <form onSubmit={handleStartResearch} className="space-y-4">
              <div className="relative">
                <Search
                  size={18}
                  className="absolute left-4 top-4 text-slate-400"
                />
                <textarea
                  id="research-query-input"
                  value={query}
                  onChange={e => setQuery(e.target.value)}
                  placeholder={EXAMPLE_QUERIES[placeholderIndex]}
                  rows={3}
                  className="input pl-11 pt-3 resize-none w-full bg-slate-50/80 border-slate-300 rounded-xl text-sm focus:bg-white focus:border-indigo-600 text-slate-900 shadow-sm"
                  onKeyDown={e => {
                    if (e.key === 'Enter' && e.metaKey) handleStartResearch(e as any);
                  }}
                />
              </div>

              {/* Research Controls: Depth & Document RAG attachment */}
              <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
                <div className="flex items-center gap-3">
                  {/* Research Depth selector */}
                  <div className="flex items-center gap-1.5 bg-slate-100 p-1 rounded-xl border border-slate-200 text-xs">
                    <span className="text-slate-600 px-2 font-semibold flex items-center gap-1">
                      <Layers size={13} /> Depth:
                    </span>
                    {(['quick', 'standard', 'deep'] as const).map(d => (
                      <button
                        key={d}
                        type="button"
                        onClick={() => setDepth(d)}
                        className={`px-3 py-1 rounded-lg capitalize font-semibold transition-all ${
                          depth === d
                            ? 'bg-indigo-600 text-white shadow-sm'
                            : 'text-slate-600 hover:text-slate-900'
                        }`}
                      >
                        {d}
                      </button>
                    ))}
                  </div>

                  {/* Document upload button for RAG */}
                  <input
                    type="file"
                    ref={fileInputRef}
                    onChange={handleFileUpload}
                    accept=".pdf,.docx,.txt,.md"
                    className="hidden"
                  />
                  {attachedDoc ? (
                    <div className="flex items-center gap-1.5 bg-indigo-50 border border-indigo-200 text-indigo-700 text-xs font-semibold px-3 py-1.5 rounded-xl shadow-sm">
                      <FileText size={13} />
                      <span className="max-w-[140px] truncate">{attachedDoc.name}</span>
                      <button
                        type="button"
                        onClick={() => setAttachedDoc(null)}
                        className="hover:text-indigo-900 ml-1"
                      >
                        <X size={12} />
                      </button>
                    </div>
                  ) : (
                    <button
                      type="button"
                      onClick={() => fileInputRef.current?.click()}
                      disabled={uploadingDoc}
                      className="flex items-center gap-1.5 bg-white hover:bg-slate-50 border border-slate-200 text-slate-700 text-xs font-semibold px-3.5 py-1.5 rounded-xl shadow-sm transition-all"
                    >
                      <Upload size={13} />
                      {uploadingDoc ? 'Uploading...' : 'Attach Doc (RAG)'}
                    </button>
                  )}
                </div>

                <div className="flex items-center gap-3">
                  <p className="text-xs text-slate-400 hidden sm:block font-medium">
                    {query.length}/2000 chars · ⌘+Enter
                  </p>
                  <button
                    type="submit"
                    id="start-research-btn"
                    disabled={submitting || query.trim().length < 10}
                    className="btn-primary flex items-center gap-2 px-5 py-2.5 rounded-xl text-sm font-bold shadow-md shadow-indigo-600/20 disabled:opacity-50"
                  >
                    {submitting ? (
                      <LoadingSpinner size="sm" />
                    ) : (
                      <>
                        <Sparkles size={16} />
                        Launch Research
                      </>
                    )}
                  </button>
                </div>
              </div>
            </form>

            {/* Example queries */}
            <div className="mt-6 pt-4 border-t border-slate-100">
              <p className="text-xs text-slate-500 mb-2 font-semibold">Try an example query:</p>
              <div className="flex flex-wrap gap-2">
                {EXAMPLE_QUERIES.slice(0, 3).map((example, i) => (
                  <button
                    key={i}
                    onClick={() => handleExampleClick(example)}
                    className="text-xs font-medium px-3 py-1.5 bg-slate-50 hover:bg-slate-100 
                               border border-slate-200 rounded-lg text-slate-700 
                               hover:text-indigo-600 transition-all text-left truncate max-w-sm shadow-sm"
                  >
                    {example}
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* ─── Statistics Row ─────────────────────────────────────────── */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {stats.map((stat, i) => (
            <div key={i} className="card bg-white border border-slate-200 rounded-2xl p-5 shadow-sm flex items-center gap-4">
              <div className={`w-12 h-12 rounded-2xl ${stat.bg} ${stat.color} flex items-center justify-center flex-shrink-0`}>
                {stat.icon}
              </div>
              <div>
                <p className="text-2xl font-extrabold text-slate-900">{stat.value}</p>
                <p className="text-xs font-medium text-slate-500 mt-0.5">{stat.label}</p>
              </div>
            </div>
          ))}
        </div>

        {/* ─── Recent Research ────────────────────────────────────────── */}
        <div>
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-base font-bold text-slate-900">Recent Research Sessions</h3>
            <button
              onClick={() => navigate('/history')}
              className="text-xs font-semibold text-indigo-600 hover:text-indigo-800 flex items-center gap-1"
            >
              View all
              <ArrowRight size={14} />
            </button>
          </div>

          {loading ? (
            <LoadingSpinner className="py-12" message="Loading research archive..." />
          ) : recentSessions.length === 0 ? (
            <div className="card bg-white border border-slate-200 rounded-2xl text-center py-12 shadow-sm">
              <TrendingUp size={40} className="text-slate-400 mx-auto mb-3" />
              <p className="text-slate-800 font-bold text-sm">No research sessions yet</p>
              <p className="text-slate-500 text-xs mt-1">
                Enter your research question above to start your first session
              </p>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {recentSessions.map(session => (
                <ResearchCard key={session.id} session={session} />
              ))}
            </div>
          )}
        </div>

        {/* ─── How It Works ───────────────────────────────────────────── */}
        <div className="card bg-white border border-slate-200 rounded-2xl p-6 shadow-sm">
          <h3 className="text-base font-bold text-slate-900 mb-4">LangGraph Multi-Agent Architecture</h3>
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
            {[
              { icon: '📋', label: 'Planner', desc: 'Deconstructs sub-queries' },
              { icon: '🔍', label: 'Researcher', desc: 'Web search & RAG' },
              { icon: '📊', label: 'Analyzer', desc: 'Atomic facts & credibility' },
              { icon: '✅', label: 'Fact Checker', desc: 'Cross-source verification' },
              { icon: '✍️', label: 'Writer', desc: 'Report synthesis & citations' },
              { icon: '⭐', label: 'Reviewer', desc: 'Quality audit & grading' },
            ].map((step, i) => (
              <div key={i} className="text-center p-3.5 rounded-xl bg-slate-50 border border-slate-200/80 shadow-sm">
                <div className="text-2xl mb-1.5">{step.icon}</div>
                <p className="text-xs font-bold text-slate-900">{step.label}</p>
                <p className="text-[11px] text-slate-500 mt-0.5 leading-snug">{step.desc}</p>
              </div>
            ))}
          </div>
        </div>

      </div>
    </div>
  );
};

export default Dashboard;
