/**
 * src/types/index.ts — Shared TypeScript Types
 * ==============================================
 * Central type definitions for the entire frontend.
 * 
 * These types mirror the Pydantic schemas in the backend (app/schemas/).
 * Keeping them in sync ensures the frontend and backend agree on data shapes.
 * 
 * In a larger project, these could be auto-generated from the OpenAPI spec
 * using tools like openapi-typescript.
 */

// ---------------------------------------------------------------------------
// Research Session Types
// ---------------------------------------------------------------------------

export type ResearchStatus =
  | 'queued'
  | 'planning'
  | 'researching'
  | 'analyzing'
  | 'fact_checking'
  | 'writing'
  | 'reviewing'
  | 'completed'
  | 'failed';

export type ResearchDepth = 'quick' | 'standard' | 'deep';

export interface ResearchSession {
  id: string;
  query: string;
  status: ResearchStatus;
  progress: number;           // 0-100
  created_at: string;         // ISO 8601
  completed_at?: string;
  current_agent?: string;
  sources_found?: number;
  message?: string;
  depth?: ResearchDepth | string;
  sources?: Source[];
  claims?: Claim[];
  report?: {
    id?: string;
    title?: string;
    executive_summary?: string;
    content?: string;
    confidence_score?: number;
    methodology?: string;
    key_takeaways?: string[];
    limitations?: string[];
  } | null;
  agent_events?: AgentEvent[];
}

export interface ResearchCreateRequest {
  query: string;
  depth?: ResearchDepth;
  document_ids?: string[];
}

export interface ResearchStatusResponse {
  id: string;
  status: ResearchStatus;
  progress: number;
  current_agent?: string;
  sources_found: number;
  error?: string;
}

export interface ResearchListResponse {
  sessions: ResearchSession[];
  total: number;
}

// ---------------------------------------------------------------------------
// Agent Event Types (SSE streaming)
// ---------------------------------------------------------------------------

export interface AgentEvent {
  agent: string;
  status: 'started' | 'running' | 'completed' | 'failed' | 'info' | 'demo_complete';
  message: string;
  timestamp: string;
  metadata?: Record<string, unknown>;
}

// ---------------------------------------------------------------------------
// Source Types
// ---------------------------------------------------------------------------

export interface Source {
  id: string;
  title: string;
  url: string;
  domain: string;
  content?: string;
  relevance_score: number;    // 0.0 - 1.0
  source_type: string;        // 'news' | 'academic' | 'government' | 'blog' | etc.
  credibility_notes?: string;
  created_at: string;
}

// ---------------------------------------------------------------------------
// Claim Types
// ---------------------------------------------------------------------------

export type ClaimStatus = 'verified' | 'unverified' | 'contradicted' | 'disputed';
export type ConfidenceLevel = 'high' | 'medium' | 'low';

export interface Claim {
  id: string;
  claim: string;
  status: ClaimStatus;
  confidence: ConfidenceLevel;
  supporting_sources: string[];   // Source IDs
  contradicting_sources: string[]; // Source IDs
  created_at: string;
}

// ---------------------------------------------------------------------------
// Report Types
// ---------------------------------------------------------------------------

export interface ResearchReport {
  id: string;
  research_session_id: string;
  content: string;             // Markdown content
  word_count?: number;
  created_at: string;
}

// ---------------------------------------------------------------------------
// Auth Types
// ---------------------------------------------------------------------------

export interface User {
  id: string;
  email: string;
  full_name?: string;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
}

export interface LoginRequest {
  username: string;   // FastAPI OAuth2 form uses 'username'
  password: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
  full_name?: string;
}

// ---------------------------------------------------------------------------
// API Response Types
// ---------------------------------------------------------------------------

export interface ApiError {
  detail: string | { msg: string; type: string }[];
  status_code?: number;
}

export interface HealthResponse {
  status: string;
  version: string;
  environment: string;
  timestamp: string;
  uptime_seconds: number;
}

// ---------------------------------------------------------------------------
// Document Types
// ---------------------------------------------------------------------------

export interface Document {
  id: string;
  filename: string;
  file_type: string;
  size_bytes: number;
  status: 'pending' | 'processing' | 'ready' | 'failed';
  message?: string;
}
