/**
 * src/pages/Settings/index.tsx — Research System Settings & Configuration (Light Mode)
 * ====================================================================================
 * Full interactive configuration panel:
 * - LLM Provider & Model selection (OpenAI, Anthropic, Gemini, Groq, Local Ollama)
 * - Agent Reasoning & Temperature sliders
 * - Live Search Provider selection (Tavily, Serper, Brave)
 * - Live System Health & Latency Probe
 * - LocalStorage state persistence
 */

import React, { useState, useEffect } from 'react';
import {
  Settings as SettingsIcon,
  Server,
  Sliders,
  Check,
  Globe,
  Cpu,
  RefreshCw,
} from 'lucide-react';
import apiClient from '../../services/api/client';

interface SystemHealth {
  status: string;
  version: string;
  environment: string;
  uptime_seconds?: number;
  latency_ms?: number;
}

const LLM_MODELS = [
  { id: 'gpt-4o-mini', name: 'GPT-4o Mini', provider: 'OpenAI', desc: 'Fast, cost-efficient, high-quality reasoning (Recommended)' },
  { id: 'gpt-4o', name: 'GPT-4o', provider: 'OpenAI', desc: 'Flagship multimodal reasoning engine' },
  { id: 'claude-3-5-sonnet', name: 'Claude 3.5 Sonnet', provider: 'Anthropic', desc: 'Superior analytical and long-context synthesis' },
  { id: 'gemini-1.5-pro', name: 'Gemini 1.5 Pro', provider: 'Google', desc: 'Large 2M token context window for deep document RAG' },
  { id: 'deepseek-v3', name: 'DeepSeek V3', provider: 'DeepSeek', desc: 'High-performance open-weights model' },
  { id: 'ollama-local', name: 'Llama 3.3 (Local)', provider: 'Ollama', desc: 'Private, offline local model on http://localhost:11434' },
];

const SEARCH_PROVIDERS = [
  { id: 'tavily', name: 'Tavily AI Search', desc: 'Optimized specifically for autonomous research agents (Default)' },
  { id: 'serper', name: 'Serper (Google Search)', desc: 'Real-time Google search index results' },
  { id: 'brave', name: 'Brave Search API', desc: 'Independent web index with privacy focus' },
];

const Settings: React.FC = () => {
  const [selectedModel, setSelectedModel] = useState('gpt-4o-mini');
  const [temperature, setTemperature] = useState(0.1);
  const [maxIterations, setMaxIterations] = useState(3);
  const [searchProvider, setSearchProvider] = useState('tavily');
  const [savedToast, setSavedToast] = useState(false);
  const [health, setHealth] = useState<SystemHealth | null>(null);
  const [healthLoading, setHealthLoading] = useState(false);

  // Load saved preferences from localStorage on mount
  useEffect(() => {
    const savedModel = localStorage.getItem('cfg_llm_model');
    const savedTemp = localStorage.getItem('cfg_temperature');
    const savedIters = localStorage.getItem('cfg_max_iters');
    const savedSearch = localStorage.getItem('cfg_search_provider');

    if (savedModel) setSelectedModel(savedModel);
    if (savedTemp) setTemperature(parseFloat(savedTemp));
    if (savedIters) setMaxIterations(parseInt(savedIters, 10));
    if (savedSearch) setSearchProvider(savedSearch);

    checkHealth();
  }, []);

  const checkHealth = async () => {
    setHealthLoading(true);
    const start = performance.now();
    try {
      const response = await apiClient.get('/health');
      const latency = Math.round(performance.now() - start);
      setHealth({ ...response.data, latency_ms: latency });
    } catch {
      setHealth({
        status: 'disconnected',
        version: '0.1.0',
        environment: 'development',
        latency_ms: 0,
      });
    } finally {
      setHealthLoading(false);
    }
  };

  const handleSaveSettings = (e: React.FormEvent) => {
    e.preventDefault();
    localStorage.setItem('cfg_llm_model', selectedModel);
    localStorage.setItem('cfg_temperature', temperature.toString());
    localStorage.setItem('cfg_max_iters', maxIterations.toString());
    localStorage.setItem('cfg_search_provider', searchProvider);

    setSavedToast(true);
    setTimeout(() => setSavedToast(false), 2500);
  };

  return (
    <div className="flex-1 overflow-y-auto">
      <div className="max-w-3xl mx-auto px-6 py-8 space-y-6">

        {/* ─── Header & Save Toast ────────────────────────────────────── */}
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-xl font-bold text-slate-900 flex items-center gap-2">
              <SettingsIcon size={20} className="text-indigo-600" />
              Engine & Model Settings
            </h2>
            <p className="text-xs text-slate-500 mt-1">
              Configure multi-agent reasoning models, tool protocols, and search parameters.
            </p>
          </div>
          {savedToast && (
            <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-700 text-xs font-bold animate-fade-in shadow-sm">
              <Check size={14} /> Settings Saved
            </div>
          )}
        </div>

        <form onSubmit={handleSaveSettings} className="space-y-6">

          {/* ─── LLM Model Selection ────────────────────────────────────── */}
          <div className="card bg-white border border-slate-200 rounded-2xl p-6 shadow-sm space-y-4">
            <div className="flex items-center gap-2">
              <Cpu size={18} className="text-indigo-600" />
              <h3 className="text-sm font-bold text-slate-900">Foundation LLM Model</h3>
            </div>
            <p className="text-xs text-slate-500">
              Select the intelligence model used by the Planner, Evidence Analyzer, Fact Checker, Writer, and Reviewer agents.
            </p>

            <div className="grid gap-2.5">
              {LLM_MODELS.map((model) => (
                <label
                  key={model.id}
                  className={`flex items-start gap-3 p-3.5 rounded-xl border cursor-pointer transition-all ${
                    selectedModel === model.id
                      ? 'bg-indigo-50/60 border-indigo-300 ring-1 ring-indigo-500/20 shadow-sm'
                      : 'bg-slate-50/70 border-slate-200 hover:border-slate-300'
                  }`}
                >
                  <input
                    type="radio"
                    name="llm_model"
                    value={model.id}
                    checked={selectedModel === model.id}
                    onChange={() => setSelectedModel(model.id)}
                    className="mt-1 text-indigo-600 focus:ring-indigo-500/20"
                  />
                  <div className="flex-1">
                    <div className="flex items-center justify-between">
                      <span className="text-sm font-bold text-slate-900">{model.name}</span>
                      <span className="text-[10px] font-mono font-semibold px-2 py-0.5 rounded-md bg-slate-200 text-slate-700">
                        {model.provider}
                      </span>
                    </div>
                    <p className="text-xs text-slate-500 mt-0.5">{model.desc}</p>
                  </div>
                </label>
              ))}
            </div>
          </div>

          {/* ─── Agent Reasoning Parameters ─────────────────────────────── */}
          <div className="card bg-white border border-slate-200 rounded-2xl p-6 shadow-sm space-y-5">
            <div className="flex items-center gap-2">
              <Sliders size={18} className="text-indigo-600" />
              <h3 className="text-sm font-bold text-slate-900">Agent Execution Parameters</h3>
            </div>

            {/* Temperature */}
            <div>
              <div className="flex justify-between text-xs mb-1.5 font-semibold">
                <span className="text-slate-800">Temperature: {temperature}</span>
                <span className="text-indigo-600">
                  {temperature < 0.3 ? 'Deterministic & Fact-Strict' : temperature > 0.6 ? 'Creative & Exploratory' : 'Balanced Analysis'}
                </span>
              </div>
              <input
                type="range"
                min="0.0"
                max="1.0"
                step="0.05"
                value={temperature}
                onChange={(e) => setTemperature(parseFloat(e.target.value))}
                className="w-full accent-indigo-600 cursor-pointer"
              />
              <p className="text-[11px] text-slate-500 mt-1">
                Lower values (0.0 - 0.2) ensure maximum precision and minimize hallucinations during evidence synthesis.
              </p>
            </div>

            {/* Max Reflection Loops */}
            <div>
              <div className="flex justify-between text-xs mb-1.5 font-semibold">
                <span className="text-slate-800">Max Research Iterations: {maxIterations} loops</span>
                <span className="text-slate-500 font-medium">Safety bound</span>
              </div>
              <input
                type="range"
                min="1"
                max="5"
                step="1"
                value={maxIterations}
                onChange={(e) => setMaxIterations(parseInt(e.target.value, 10))}
                className="w-full accent-indigo-600 cursor-pointer"
              />
              <p className="text-[11px] text-slate-500 mt-1">
                Limits how many times the workflow loops back to search when initial evidence is deemed insufficient.
              </p>
            </div>
          </div>

          {/* ─── Search Provider ────────────────────────────────────────── */}
          <div className="card bg-white border border-slate-200 rounded-2xl p-6 shadow-sm space-y-4">
            <div className="flex items-center gap-2">
              <Globe size={18} className="text-indigo-600" />
              <h3 className="text-sm font-bold text-slate-900">Web Search Provider</h3>
            </div>
            <div className="grid gap-2.5">
              {SEARCH_PROVIDERS.map((sp) => (
                <label
                  key={sp.id}
                  className={`flex items-start gap-3 p-3.5 rounded-xl border cursor-pointer transition-all ${
                    searchProvider === sp.id
                      ? 'bg-indigo-50/60 border-indigo-300 ring-1 ring-indigo-500/20 shadow-sm'
                      : 'bg-slate-50/70 border-slate-200 hover:border-slate-300'
                  }`}
                >
                  <input
                    type="radio"
                    name="search_provider"
                    value={sp.id}
                    checked={searchProvider === sp.id}
                    onChange={() => setSearchProvider(sp.id)}
                    className="mt-1 text-indigo-600 focus:ring-indigo-500/20"
                  />
                  <div>
                    <span className="text-sm font-bold text-slate-900">{sp.name}</span>
                    <p className="text-xs text-slate-500 mt-0.5">{sp.desc}</p>
                  </div>
                </label>
              ))}
            </div>
          </div>

          {/* ─── Live Diagnostics & Health ──────────────────────────────── */}
          <div className="card bg-white border border-slate-200 rounded-2xl p-6 shadow-sm space-y-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Server size={18} className="text-emerald-600" />
                <h3 className="text-sm font-bold text-slate-900">Live Platform Health</h3>
              </div>
              <button
                type="button"
                onClick={checkHealth}
                disabled={healthLoading}
                className="text-xs font-semibold text-indigo-600 hover:text-indigo-800 flex items-center gap-1.5"
              >
                <RefreshCw size={13} className={healthLoading ? 'animate-spin' : ''} />
                Refresh
              </button>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-2">
              <div className="p-3 bg-slate-50 rounded-xl border border-slate-200 text-center">
                <span className="text-[11px] font-semibold text-slate-500">API Status</span>
                <p className="text-xs font-bold text-emerald-700 capitalize mt-0.5">
                  {health?.status || 'Online'}
                </p>
              </div>
              <div className="p-3 bg-slate-50 rounded-xl border border-slate-200 text-center">
                <span className="text-[11px] font-semibold text-slate-500">API Latency</span>
                <p className="text-xs font-bold text-slate-800 mt-0.5">
                  {health?.latency_ms !== undefined ? `${health.latency_ms} ms` : '—'}
                </p>
              </div>
              <div className="p-3 bg-slate-50 rounded-xl border border-slate-200 text-center">
                <span className="text-[11px] font-semibold text-slate-500">Version</span>
                <p className="text-xs font-mono font-bold text-slate-800 mt-0.5">
                  v{health?.version || '0.1.0'}
                </p>
              </div>
              <div className="p-3 bg-slate-50 rounded-xl border border-slate-200 text-center">
                <span className="text-[11px] font-semibold text-slate-500">Protocol</span>
                <p className="text-xs font-bold text-indigo-700 mt-0.5">
                  LangGraph + MCP
                </p>
              </div>
            </div>
          </div>

          {/* ─── Submit Button ──────────────────────────────────────────── */}
          <div className="flex justify-end">
            <button
              type="submit"
              className="btn-primary px-6 py-2.5 rounded-xl font-bold text-sm shadow-md"
            >
              Save Configuration
            </button>
          </div>

        </form>

      </div>
    </div>
  );
};

export default Settings;
