# Architecture Documentation
# Multi-Agent Research Assistant

## Overview

This document explains the complete system architecture — every layer, why it exists, and how data flows through it.

---

## Full Stack Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                              │
│                                                                     │
│  Browser: React + Vite + TypeScript + Tailwind CSS                 │
│                                                                     │
│  Pages:  Dashboard │ New Research │ Progress │ Results │ History    │
│  State:  React Context + local component state                      │
│  API:    Centralized axios service layer (src/services/)            │
└────────────────────────┬────────────────────────────────────────────┘
                         │
              REST API calls + SSE streaming
              Authorization: Bearer <JWT>
                         │
┌────────────────────────▼────────────────────────────────────────────┐
│                        FASTAPI BACKEND                              │
│                                                                     │
│  app/main.py           → Application entry, middleware, routers     │
│  app/core/config.py    → Pydantic settings (env vars)              │
│  app/core/security.py  → JWT + bcrypt                              │
│  app/core/logging.py   → Structured logging                        │
│                                                                     │
│  app/api/routes/       → HTTP route handlers (thin layer)          │
│    health.py           → GET /health, GET /health/ready            │
│    auth.py             → POST /auth/register, /login, GET /me      │
│    research.py         → POST/GET /research, GET /stream           │
│    documents.py        → POST /documents/upload                    │
│                                                                     │
│  app/schemas/          → Pydantic request/response schemas         │
│  app/api/dependencies/ → FastAPI dependency injection              │
└────────────────────────┬────────────────────────────────────────────┘
                         │
              Background task trigger
              (research runs async)
                         │
┌────────────────────────▼────────────────────────────────────────────┐
│                  RESEARCH ORCHESTRATION SERVICE                     │
│                                                                     │
│  app/services/research_service.py                                  │
│                                                                     │
│  Responsibilities:                                                  │
│  - Validate and prepare research context                           │
│  - Initialize LangGraph state                                      │
│  - Invoke the LangGraph workflow                                   │
│  - Stream events back to the SSE endpoint                          │
│  - Persist results to PostgreSQL                                   │
└────────────────────────┬────────────────────────────────────────────┘
                         │
              Invokes LangGraph workflow
                         │
┌────────────────────────▼────────────────────────────────────────────┐
│                     LANGGRAPH WORKFLOW                              │
│                                                                     │
│  app/graph/state.py    → ResearchState (shared typed state dict)   │
│  app/graph/nodes.py    → Node functions (one per agent action)     │
│  app/graph/edges.py    → Conditional routing logic                 │
│  app/graph/workflow.py → Graph assembly: nodes + edges + compile   │
│                                                                     │
│  Workflow:                                                          │
│  START → planner_node → researcher_node → analyzer_node           │
│        → fact_checker_node → [quality_router]                      │
│        ├── insufficient → researcher_node (up to MAX_ITERATIONS)   │
│        └── sufficient  → writer_node → reviewer_node → END        │
└────────────────────────┬────────────────────────────────────────────┘
                         │
              Each node calls one or more agents
                         │
┌────────────────────────▼────────────────────────────────────────────┐
│                    SPECIALIZED AGENTS                               │
│                                                                     │
│  app/agents/planner.py          → Research planning                │
│  app/agents/researcher.py       → Web search + source extraction   │
│  app/agents/evidence_analyzer.py→ Source quality + deduplication   │
│  app/agents/fact_checker.py     → Claim verification               │
│  app/agents/writer.py           → Report generation                │
│  app/agents/reviewer.py         → Quality review                   │
│                                                                     │
│  All agents:                                                        │
│  - Use LangChain for LLM calls                                     │
│  - Use structured Pydantic outputs (not raw LLM text)              │
│  - Treat retrieved content as UNTRUSTED DATA (prompt injection)    │
│  - Log their activity with research_id context                     │
└────────────────────────┬────────────────────────────────────────────┘
                         │
              Agents call tools via MCP
                         │
┌────────────────────────▼────────────────────────────────────────────┐
│                  TOOL LAYER + MCP INTERFACE                         │
│                                                                     │
│  Direct Tools (app/tools/):                                        │
│  - search.py        → Web search via Tavily/Serper API            │
│  - web_fetch.py     → Retrieve + clean webpage content             │
│  - source_analyzer.py → Relevance scoring                          │
│  - citation.py      → Generate citations from sources              │
│                                                                     │
│  MCP Layer (app/mcp/):                                             │
│  - client.py        → MCP protocol client                         │
│  - tools.py         → Tool definitions (schema + handler)          │
│  - servers/         → MCP server implementations                  │
│                                                                     │
│  MCP exposes tools through a standardized protocol so that:        │
│  - Tools can be swapped without changing agent code                │
│  - Tools can run in separate processes/services                    │
│  - Tool usage is consistent and testable                           │
└────────────────────────┬────────────────────────────────────────────┘
                         │
              Agents retrieve + search web
                         │
┌────────────────────────▼────────────────────────────────────────────┐
│                    EXTERNAL DATA SOURCES                            │
│                                                                     │
│  - Tavily Search API (structured web search)                       │
│  - Live webpages (fetched via httpx)                               │
│  - User-uploaded documents (PDF, DOCX, TXT)                        │
│                                                                     │
│  IMPORTANT: All external content is treated as UNTRUSTED DATA.     │
│  It is passed to agents in a separate "retrieved_content" field,   │
│  never injected directly into the system prompt.                   │
└────────────────────────┬────────────────────────────────────────────┘
                         │
              Results stored + retrieved
                         │
┌────────────────────────▼────────────────────────────────────────────┐
│                  PERSISTENCE LAYER                                  │
│                                                                     │
│  PostgreSQL 16 (main database)                                     │
│  ├── users                 → Authentication                        │
│  ├── research_sessions     → Research lifecycle                    │
│  ├── research_tasks        → Individual agent tasks                │
│  ├── sources               → Retrieved web sources                 │
│  ├── claims                → Fact-checked claims                   │
│  ├── reports               → Final research reports                │
│  ├── documents             → User-uploaded document metadata       │
│  └── document_chunks       → RAG chunks + pgvector embeddings      │
│                                                                     │
│  pgvector extension: enables cosine similarity search over         │
│  document embeddings for RAG retrieval                             │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Why Each Technology Was Chosen

### FastAPI
- **Async-native**: Research involves I/O-heavy operations (LLM calls, web fetching). Async prevents thread blocking.
- **Automatic OpenAPI docs**: Swagger UI generated from type hints — no manual API documentation needed.
- **Pydantic integration**: Request/response validation is automatic and type-safe.
- **SSE support**: Native `StreamingResponse` for real-time progress updates.

### LangGraph
- **Stateful workflows**: Unlike simple LangChain chains, LangGraph maintains a shared state across agent calls.
- **Conditional routing**: Edges can route to different nodes based on state (e.g., re-research if quality insufficient).
- **Loop prevention**: Built-in iteration counting prevents infinite agent loops.
- **Checkpointing**: Can save and resume workflow state (useful for long research tasks).

### PostgreSQL + pgvector
- **Single database for everything**: Relational data (users, sessions) AND vector embeddings in one system.
- **Reduces infrastructure complexity**: No separate vector database service needed.
- **pgvector**: Adds `vector` data type and cosine similarity operators to PostgreSQL.
- **ACID compliance**: Research sessions, sources, and reports are stored reliably.

### JWT Authentication
- **Stateless**: No server-side session storage needed.
- **Scalable**: Multiple backend instances can verify tokens without shared session state.
- **Standard**: Universally supported by frontend frameworks and API clients.

### SSE (Server-Sent Events) for Real-Time Progress
- **Simpler than WebSockets**: Unidirectional (server → client) which is all we need for progress updates.
- **Auto-reconnect**: Browser SSE API reconnects automatically on connection loss.
- **HTTP/1.1 compatible**: Works through proxies and load balancers without special configuration.

---

## Data Flow: Research Request

```
1. User submits query "Compare AI adoption in Pakistan and India"

2. POST /api/v1/research
   Body: {"query": "...", "depth": "standard"}
   Response: {"id": "uuid", "status": "queued"}  ← Immediate 202 response

3. GET /api/v1/research/{id}/stream  ← Frontend opens SSE connection

4. Background: ResearchService.run_research(research_id)

5. LangGraph workflow starts:
   
   a. PlannerAgent receives query
      LLM generates: ResearchPlan (5-8 subtasks)
      Event: {"agent": "planner", "status": "completed", "message": "Plan created"}
   
   b. ResearchAgent receives subtasks
      For each subtask:
        - MCP search_web(query) → Tavily API → 10 results
        - MCP fetch_url(url) → httpx → cleaned HTML
        - Extract Source objects with metadata
      Event: {"agent": "researcher", "message": "Found 14 sources"}
   
   c. EvidenceAnalyzer receives sources
      - Deduplicates by URL hash
      - Scores relevance (0.0 - 1.0)
      - Groups by topic
      Event: {"agent": "analyzer", "message": "Analyzed 14 sources, 11 unique"}
   
   d. FactChecker receives sources + claims
      - Extracts key claims from sources
      - Checks each claim against evidence
      - Flags conflicts and unsupported claims
      Decision: quality_threshold_met?
      
   e. If NO (iterations < MAX_RESEARCH_ITERATIONS):
      → Go back to ResearchAgent with targeted queries
   
   f. If YES:
      WriterAgent generates structured report
      FinalReviewer checks quality
   
6. Report stored to PostgreSQL
7. SSE event: {"status": "completed"}
8. Frontend fetches GET /api/v1/research/{id}/report
9. User reads report with citations
```
