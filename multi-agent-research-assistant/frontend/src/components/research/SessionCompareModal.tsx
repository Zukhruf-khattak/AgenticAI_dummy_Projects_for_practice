/**
 * src/components/research/SessionCompareModal.tsx — Side-by-Side Research Comparison Modal (Light Mode)
 * ====================================================================================================
 * Displays a side-by-side comparative matrix of two completed multi-agent research sessions.
 */

import React, { useState, useEffect } from 'react';
import { X, ExternalLink, CheckCircle2, BookOpen, Layers } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import type { ResearchSession } from '../../types';
import researchService from '../../services/researchService';
import LoadingSpinner from '../common/LoadingSpinner';

interface SessionCompareModalProps {
  sessionA: ResearchSession;
  sessionB: ResearchSession;
  onClose: () => void;
}

const SessionCompareModal: React.FC<SessionCompareModalProps> = ({
  sessionA: initialA,
  sessionB: initialB,
  onClose,
}) => {
  const navigate = useNavigate();
  const [dataA, setDataA] = useState<ResearchSession>(initialA);
  const [dataB, setDataB] = useState<ResearchSession>(initialB);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      researchService.get(initialA.id).catch(() => initialA),
      researchService.get(initialB.id).catch(() => initialB),
    ])
      .then(([resA, resB]) => {
        setDataA(resA);
        setDataB(resB);
      })
      .finally(() => setLoading(false));
  }, [initialA.id, initialB.id]);

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-6 bg-slate-900/50 backdrop-blur-sm animate-fade-in">
      <div className="bg-white border border-slate-200 rounded-2xl w-full max-w-5xl max-h-[90vh] flex flex-col shadow-2xl overflow-hidden animate-slide-up">
        
        {/* Modal Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 bg-slate-50/80">
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-xl bg-indigo-50 text-indigo-600 border border-indigo-100">
              <Layers size={20} />
            </div>
            <div>
              <h3 className="text-base font-bold text-slate-900">Comparative Research Matrix</h3>
              <p className="text-xs text-slate-500">Side-by-side cross-analysis of synthesized agent outputs</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 text-slate-400 hover:text-slate-700 rounded-lg hover:bg-slate-100 transition-colors"
          >
            <X size={18} />
          </button>
        </div>

        {/* Modal Body: Split view */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6 bg-slate-50/50">
          {loading ? (
            <LoadingSpinner className="py-20" message="Synthesizing comparison matrix..." />
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              
              {/* Session A Card */}
              <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm space-y-4">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold px-2.5 py-1 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200">
                    Investigation Alpha
                  </span>
                  <button
                    onClick={() => {
                      onClose();
                      navigate(`/research/${dataA.id}`);
                    }}
                    className="text-xs text-indigo-600 hover:text-indigo-800 flex items-center gap-1 font-semibold"
                  >
                    Full Report <ExternalLink size={12} />
                  </button>
                </div>

                <h4 className="text-sm font-bold text-slate-900 line-clamp-2">{dataA.query}</h4>

                {/* Metrics Grid */}
                <div className="grid grid-cols-3 gap-2 text-center">
                  <div className="bg-slate-50 p-2.5 rounded-xl border border-slate-200">
                    <span className="text-[10px] font-semibold text-slate-500 block">Depth</span>
                    <span className="text-xs font-bold text-slate-800 capitalize">{dataA.depth || 'Standard'}</span>
                  </div>
                  <div className="bg-slate-50 p-2.5 rounded-xl border border-slate-200">
                    <span className="text-[10px] font-semibold text-slate-500 block">Sources</span>
                    <span className="text-xs font-bold text-teal-700">{dataA.sources?.length || dataA.sources_found || 0}</span>
                  </div>
                  <div className="bg-slate-50 p-2.5 rounded-xl border border-slate-200">
                    <span className="text-[10px] font-semibold text-slate-500 block">Claims</span>
                    <span className="text-xs font-bold text-emerald-700">{dataA.claims?.length || 0}</span>
                  </div>
                </div>

                {/* Executive Summary */}
                <div className="space-y-1.5">
                  <span className="text-xs font-bold text-slate-800 flex items-center gap-1.5">
                    <BookOpen size={14} className="text-indigo-600" /> Executive Summary
                  </span>
                  <p className="text-xs text-slate-600 leading-relaxed bg-slate-50 p-3.5 rounded-xl border border-slate-200 line-clamp-6">
                    {dataA.report?.executive_summary || 'No summary available yet for this investigation.'}
                  </p>
                </div>

                {/* Key Takeaways */}
                {dataA.report?.key_takeaways && dataA.report.key_takeaways.length > 0 && (
                  <div className="space-y-1.5">
                    <span className="text-xs font-bold text-slate-800 flex items-center gap-1.5">
                      <CheckCircle2 size={14} className="text-emerald-600" /> Key Insights
                    </span>
                    <ul className="space-y-1.5 text-xs text-slate-700">
                      {dataA.report.key_takeaways.slice(0, 3).map((takeaway: string, idx: number) => (
                        <li key={idx} className="flex items-start gap-2">
                          <span className="text-indigo-600 font-bold">•</span>
                          <span>{takeaway}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>

              {/* Session B Card */}
              <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm space-y-4">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold px-2.5 py-1 rounded-full bg-teal-50 text-teal-700 border border-teal-200">
                    Investigation Beta
                  </span>
                  <button
                    onClick={() => {
                      onClose();
                      navigate(`/research/${dataB.id}`);
                    }}
                    className="text-xs text-teal-700 hover:text-teal-900 flex items-center gap-1 font-semibold"
                  >
                    Full Report <ExternalLink size={12} />
                  </button>
                </div>

                <h4 className="text-sm font-bold text-slate-900 line-clamp-2">{dataB.query}</h4>

                {/* Metrics Grid */}
                <div className="grid grid-cols-3 gap-2 text-center">
                  <div className="bg-slate-50 p-2.5 rounded-xl border border-slate-200">
                    <span className="text-[10px] font-semibold text-slate-500 block">Depth</span>
                    <span className="text-xs font-bold text-slate-800 capitalize">{dataB.depth || 'Standard'}</span>
                  </div>
                  <div className="bg-slate-50 p-2.5 rounded-xl border border-slate-200">
                    <span className="text-[10px] font-semibold text-slate-500 block">Sources</span>
                    <span className="text-xs font-bold text-teal-700">{dataB.sources?.length || dataB.sources_found || 0}</span>
                  </div>
                  <div className="bg-slate-50 p-2.5 rounded-xl border border-slate-200">
                    <span className="text-[10px] font-semibold text-slate-500 block">Claims</span>
                    <span className="text-xs font-bold text-emerald-700">{dataB.claims?.length || 0}</span>
                  </div>
                </div>

                {/* Executive Summary */}
                <div className="space-y-1.5">
                  <span className="text-xs font-bold text-slate-800 flex items-center gap-1.5">
                    <BookOpen size={14} className="text-teal-600" /> Executive Summary
                  </span>
                  <p className="text-xs text-slate-600 leading-relaxed bg-slate-50 p-3.5 rounded-xl border border-slate-200 line-clamp-6">
                    {dataB.report?.executive_summary || 'No summary available yet for this investigation.'}
                  </p>
                </div>

                {/* Key Takeaways */}
                {dataB.report?.key_takeaways && dataB.report.key_takeaways.length > 0 && (
                  <div className="space-y-1.5">
                    <span className="text-xs font-bold text-slate-800 flex items-center gap-1.5">
                      <CheckCircle2 size={14} className="text-emerald-600" /> Key Insights
                    </span>
                    <ul className="space-y-1.5 text-xs text-slate-700">
                      {dataB.report.key_takeaways.slice(0, 3).map((takeaway: string, idx: number) => (
                        <li key={idx} className="flex items-start gap-2">
                          <span className="text-teal-600 font-bold">•</span>
                          <span>{takeaway}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>

            </div>
          )}
        </div>

        {/* Modal Footer */}
        <div className="px-6 py-3.5 border-t border-slate-200 bg-white flex items-center justify-end">
          <button
            onClick={onClose}
            className="btn-secondary text-xs px-4 py-2"
          >
            Close Comparison
          </button>
        </div>

      </div>
    </div>
  );
};

export default SessionCompareModal;
