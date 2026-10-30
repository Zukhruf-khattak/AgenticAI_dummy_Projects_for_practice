# Multi-Agent Research Assistant — Backend

## Overview

This is the Python/FastAPI backend for the Multi-Agent Research Assistant. It serves as the orchestration layer between the React frontend and the LangGraph multi-agent workflow.

## Architecture

```
FastAPI (main.py)
├── /api/v1/health      → Liveness + readiness checks
├── /api/v1/auth        → Registration, login, JWT
├── /api/v1/research    → Research session management + SSE streaming
└── /api/v1/documents   → Document upload for RAG

app/
├── api/routes/         → HTTP request handlers (thin layer, no business logic)
├── agents/             → LangGraph agent implementations (Phase 3-5)
├── graph/              → LangGraph state, nodes, edges, workflow (Phase 3)
├── tools/              → Research tools: search, web fetch, etc. (Phase 4)
├── mcp/                → MCP client + tool servers (Phase 8)
├── rag/                → Document loading, chunking, embeddings (Phase 7)
├── models/             → SQLAlchemy ORM models (Phase 6)
├── schemas/            → Pydantic request/response schemas
├── services/           → Business logic services (Phase 3+)
├── database/           → DB connection, session management (Phase 6)
└── core/               → Config, security, logging
```

## Current Phase: 1 — Foundation

Phase 1 establishes the project structure, API contract, and development environment.

**What's working:**
- FastAPI server with health endpoints
- CORS configuration for React frontend
- Pydantic configuration with `.env` support
- Structured logging
- Authentication schema stubs
- Research session schema stubs with SSE stream demo
- Document upload validation stubs

**What's coming:**
- Phase 2: LLM service integration
- Phase 3: LangGraph state machine
- Phase 4: Search and web tools
- Phase 5: Multi-agent workflow
- Phase 6: PostgreSQL + SQLAlchemy
- Phase 7: RAG pipeline
- Phase 8: MCP integration

## Setup

### Prerequisites
- Python 3.12+
- PostgreSQL 16+ (not required for Phase 1)

### Installation

```bash
# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Activate (macOS/Linux)
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your settings
```

### Running

```bash
uvicorn app.main:app --reload --port 8000
```

**API Documentation:** http://localhost:8000/docs  
**Health Check:** http://localhost:8000/api/v1/health

## Environment Variables

See [.env.example](.env.example) for all required environment variables.

Key variables for Phase 1:
- `ENVIRONMENT` — development/staging/production
- `BACKEND_CORS_ORIGINS` — React frontend URL(s)
- `LOG_LEVEL` — INFO/DEBUG/WARNING

## Testing

```bash
pytest tests/ -v
pytest tests/unit/ -v
```

## API Reference

| Method | Endpoint | Description |
|--------|---------|-------------|
| GET | `/api/v1/health` | Liveness check |
| GET | `/api/v1/health/ready` | Readiness check |
| POST | `/api/v1/auth/register` | Register user |
| POST | `/api/v1/auth/login` | Login |
| GET | `/api/v1/auth/me` | Current user |
| POST | `/api/v1/research` | Start research |
| GET | `/api/v1/research` | List research |
| GET | `/api/v1/research/{id}` | Get research |
| GET | `/api/v1/research/{id}/status` | Status |
| GET | `/api/v1/research/{id}/stream` | SSE stream |
| DELETE | `/api/v1/research/{id}` | Delete |
| POST | `/api/v1/documents/upload` | Upload doc |
