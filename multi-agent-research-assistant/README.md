# Multi-Agent Research Assistant

<div align="center">

![Python](https://img.shields.io/badge/Python-3.12+-blue?style=flat-square&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-green?style=flat-square&logo=fastapi)
![React](https://img.shields.io/badge/React-18+-blue?style=flat-square&logo=react)
![LangGraph](https://img.shields.io/badge/LangGraph-0.2+-purple?style=flat-square)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16+-blue?style=flat-square&logo=postgresql)
![Docker](https://img.shields.io/badge/Docker-Ready-blue?style=flat-square&logo=docker)

**A production-style, multi-agent AI research platform built for portfolio demonstration.**

[Architecture](#architecture) · [Features](#features) · [Installation](#installation) · [API Docs](#api-documentation) · [Agent Workflow](#agent-workflow)

</div>

---

## Overview

The **Multi-Agent Research Assistant** is a full-stack AI application that automates the research process. Instead of querying a single LLM and accepting its output, the system coordinates multiple specialized AI agents through a structured workflow — planning, searching, fact-checking, and synthesizing evidence before generating a final research report.

This project demonstrates real-world Agentic AI engineering across the full stack: Python/FastAPI backend, React/Vite/Tailwind frontend, LangGraph multi-agent orchestration, MCP (Model Context Protocol) tool integration, RAG with pgvector, and PostgreSQL persistence.

---

## Problem

Manual research is time-consuming and error-prone:

- Searching multiple websites and comparing results takes hours
- Important conflicting information is easily missed  
- Tracking sources and generating citations is tedious
- Single LLM responses hallucinate and lack real-world grounding

---

## Solution

Instead of asking an LLM "tell me about X", this system performs an actual research workflow:

```
RESEARCH → VERIFY → SYNTHESIZE → REPORT
```

Specialized agents collaborate through a structured LangGraph workflow:

1. **Planner** — understands the question and creates a research plan  
2. **Researcher** — searches the web and collects evidence  
3. **Evidence Analyzer** — groups, deduplicates, and assesses source quality  
4. **Fact Checker** — verifies claims and flags contradictions  
5. **Writer** — generates a structured, cited research report  
6. **Reviewer** — validates report quality before delivery  

---

## Features

- 🔍 **Multi-agent research workflow** via LangGraph
- 🌐 **Live web search** with source collection and relevance scoring
- ✅ **Automated fact-checking** with conflict detection
- 📄 **Structured report generation** with citations
- 📊 **Real-time progress streaming** via Server-Sent Events
- 📁 **Document upload + RAG** (PDF, TXT, DOCX)
- 🔐 **JWT authentication** with secure session management
- 🗄️ **PostgreSQL persistence** with pgvector embeddings
- 🔧 **MCP tool integration** for extensible agent tooling
- 🐳 **Docker-ready** deployment
- 📝 **Research history** with export (Markdown/PDF)

---

## Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                        React Frontend                          │
│                   (Vite + TypeScript + Tailwind)               │
└──────────────────────────┬─────────────────────────────────────┘
                           │  REST API + SSE
┌──────────────────────────▼─────────────────────────────────────┐
│                       FastAPI Backend                          │
│              (Python 3.12 · Async · Pydantic)                  │
└──────────────────────────┬─────────────────────────────────────┘
                           │
┌──────────────────────────▼─────────────────────────────────────┐
│                   Research Orchestration Service               │
└──────────────────────────┬─────────────────────────────────────┘
                           │
┌──────────────────────────▼─────────────────────────────────────┐
│                    LangGraph Workflow                          │
│                                                                │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐      │
│  │ Planner  │→ │Researcher│→ │Evidence  │→ │   Fact   │      │
│  │  Agent   │  │  Agent   │  │Analyzer  │  │ Checker  │      │
│  └──────────┘  └──────────┘  └──────────┘  └────┬─────┘      │
│                                                  │             │
│                   ┌──────────────────────────────┘             │
│                   │ Quality threshold met?                     │
│                   ├── NO  → Additional Research (max 3 iters) │
│                   └── YES → Writer → Reviewer → END           │
└──────────────────────────┬─────────────────────────────────────┘
                           │
              ┌────────────┼─────────────┐
              │            │             │
       ┌──────▼──┐  ┌──────▼──┐  ┌──────▼──┐
       │MCP Tools│  │ pgvector│  │Postgres │
       │(Search, │  │  (RAG   │  │(Sessions│
       │  Fetch) │  │Embeddings│  │ Reports)│
       └─────────┘  └─────────┘  └─────────┘
```

See [docs/architecture.md](docs/architecture.md) for the full detailed architecture.

---

## Agent Workflow

```
User Query → API → Research Session Created
     ↓
Planner Agent (generates research plan + subtasks)
     ↓
Research Agent (searches web, collects sources)
     ↓
Evidence Analyzer (deduplication, relevance scoring)
     ↓
Fact Checker (claim verification, conflict detection)
     ↓
Quality threshold reached?
  ├── NO → Additional Research (max 3 iterations)
  └── YES ↓
     Writer Agent (structured report with citations)
     ↓
Final Reviewer (coherence, citation check)
     ↓
Report stored → Frontend notified → User reads report
```

See [docs/agent-workflow.md](docs/agent-workflow.md) for full lifecycle documentation.

---

## Technologies

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | React 18 + Vite + TypeScript | UI framework |
| Styling | Tailwind CSS | Component styling |
| Backend | Python 3.12 + FastAPI | REST API server |
| Orchestration | LangGraph | Multi-agent workflow |
| LLM | LangChain + OpenAI-compatible | LLM abstraction |
| Database | PostgreSQL 16 | Persistence |
| Embeddings | pgvector | RAG vector storage |
| Tool Protocol | MCP (Model Context Protocol) | Agent tool integration |
| Auth | JWT (python-jose) | Authentication |
| Containerization | Docker + Docker Compose | Deployment |
| Testing | pytest + Vitest | Test suites |

---

## MCP Architecture

The Model Context Protocol (MCP) is a standardized way for AI agents to discover and call external tools. Instead of hardcoding tool logic inside each agent, MCP exposes tools through a defined interface.

```
Agent → MCP Client → MCP Server → Tool Execution → Result
```

Available MCP tools:
- `search_web(query)` — Web search via search API
- `fetch_url(url)` — Retrieve webpage content
- `save_source(...)` — Persist source to database
- `retrieve_sources(research_id)` — Load sources from database

See [docs/mcp.md](docs/mcp.md) for full MCP documentation.

---

## RAG Architecture

Documents uploaded by the user are processed through a RAG pipeline:

1. **Load** — PDF/TXT/DOCX parsing
2. **Chunk** — Semantic text splitting
3. **Embed** — Vector embeddings generation
4. **Store** — pgvector in PostgreSQL
5. **Retrieve** — Similarity search during research
6. **Augment** — Retrieved chunks given to agents as additional context

---

## Database Design

Core tables: `users`, `research_sessions`, `research_tasks`, `sources`, `claims`, `reports`, `documents`, `document_chunks`

See [docs/database.md](docs/database.md) for the full schema with foreign keys and indexes.

---

## API Documentation

| Method | Endpoint | Description |
|--------|---------|-------------|
| POST | `/api/v1/auth/register` | Register user |
| POST | `/api/v1/auth/login` | Login, receive JWT |
| GET | `/api/v1/auth/me` | Current user profile |
| POST | `/api/v1/research` | Start research session |
| GET | `/api/v1/research` | Research history |
| GET | `/api/v1/research/{id}` | Research details |
| GET | `/api/v1/research/{id}/status` | Live status |
| GET | `/api/v1/research/{id}/report` | Final report |
| GET | `/api/v1/research/{id}/sources` | Retrieved sources |
| GET | `/api/v1/research/{id}/stream` | SSE progress stream |
| POST | `/api/v1/documents/upload` | Upload document for RAG |
| GET | `/api/v1/health` | Health check |

Interactive API docs available at `/docs` (Swagger UI) and `/redoc`.

---

## Installation

### Prerequisites

- Python 3.12+
- Node.js 20+
- PostgreSQL 16+
- Docker + Docker Compose (optional)

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/multi-agent-research-assistant.git
cd multi-agent-research-assistant
```

### 2. Backend setup

```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API keys and database URL
```

### 3. Frontend setup

```bash
cd frontend
npm install
cp .env.example .env.local
# Edit .env.local with your API URL
```

### 4. Database setup

```bash
cd backend
alembic upgrade head
```

---

## Environment Variables

### Backend (`backend/.env`)

```
# Database
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/research_assistant

# LLM Provider (OpenAI-compatible)
LLM_API_KEY=your_api_key_here
LLM_MODEL=gpt-4o-mini
LLM_BASE_URL=https://api.openai.com/v1
LLM_TEMPERATURE=0.1

# Embeddings
EMBEDDING_MODEL=text-embedding-3-small

# Search
SEARCH_API_KEY=your_tavily_or_serper_key
SEARCH_PROVIDER=tavily

# Auth
JWT_SECRET_KEY=your_very_long_random_secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# App
BACKEND_CORS_ORIGINS=["http://localhost:5173"]
LOG_LEVEL=INFO
```

### Frontend (`frontend/.env.local`)

```
VITE_API_URL=http://localhost:8000
```

---

## Running Locally

### Backend

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm run dev
```

Frontend: http://localhost:5173  
Backend API: http://localhost:8000  
API Docs: http://localhost:8000/docs

---

## Docker Setup

```bash
# Build and start all services
docker-compose up --build

# Run in background
docker-compose up -d --build

# Stop
docker-compose down
```

---

## Testing

### Backend

```bash
cd backend
pytest tests/ -v
pytest tests/unit/ -v        # Unit tests only
pytest tests/integration/ -v  # Integration tests only
```

### Frontend

```bash
cd frontend
npm run test
```

---

## Example Research Query

```
Compare the impact of artificial intelligence on software engineering 
jobs in Pakistan and India from 2023 to 2026.
```

The system will:
1. Plan 6-8 research subtasks
2. Search 10-20 web sources per subtask
3. Analyze and cross-reference evidence
4. Fact-check key statistical claims
5. Generate a structured 2000-4000 word report with citations

---

## Security

- Passwords hashed with bcrypt
- JWT tokens with expiration
- All routes require authentication except `/health` and `/auth/*`
- Input validation with Pydantic
- Retrieved web content treated as untrusted data (prompt injection defense)
- CORS restricted to configured origins
- File uploads validated by type and size
- SQL injection prevented by SQLAlchemy ORM

See [docs/security.md](docs/security.md) for detailed security documentation.

---

## Limitations

- Research quality depends on LLM quality and search API results
- Search APIs may have rate limits affecting research speed
- Some websites block automated content retrieval
- LLM hallucination cannot be completely eliminated (system mitigates, not eliminates)
- PDF parsing quality varies by document format
- Real-time streaming requires persistent connection

---

## Future Improvements

- Voice research input
- Scheduled/recurring research jobs
- Email delivery of research reports
- Team workspaces and collaboration
- Citation export in APA/MLA/Chicago formats
- Academic paper search (arXiv, PubMed)
- Multilingual research support
- Knowledge graph visualization
- Custom agent configuration
- Browser automation for paywalled content

---

## Deployment

See [docs/deployment.md](docs/deployment.md) for production deployment guide covering:
- Environment hardening
- Reverse proxy setup (Nginx)
- TLS/SSL configuration
- Database connection pooling
- Background task processing
- Monitoring and alerting

---

## Author

Built as a portfolio project demonstrating production-oriented Agentic AI engineering.

---

## License

MIT License — see [LICENSE](LICENSE) for details.
