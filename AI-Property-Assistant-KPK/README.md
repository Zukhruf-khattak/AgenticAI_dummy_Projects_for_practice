# AI Property Assistant for KPK

> **Educational & Learning Disclaimer:** This project uses synthetic practice property data and educational guidelines for research, demonstration, and learning purposes. Property records and listings are synthetic demo data and do not represent real-world legal commitments or financial advice.

An Agentic AI Property Assistant for Khyber Pakhtunkhwa (KPK), Pakistan — featuring multi-agent orchestration, FastMCP tool integration, Chroma RAG document retrieval, real-time Server-Sent Events (SSE) streaming, and a modern dark glassmorphic React interface.

---

## Table of Contents
1. [Project Overview](#1-project-overview)
2. [End-to-End System Architecture](#2-end-to-end-system-architecture)
3. [LangGraph Multi-Agent Workflow](#3-langgraph-multi-agent-workflow)
4. [FastMCP Server & Database Layer](#4-fastmcp-server--database-layer)
5. [RAG Document Pipeline](#5-rag-document-pipeline)
6. [Frontend UI & Real-Time Streaming](#6-frontend-ui--real-time-streaming)
7. [API Endpoints Reference](#7-api-endpoints-reference)
8. [Getting Started & Local Development](#8-getting-started--local-development)
9. [Docker Deployment](#9-docker-deployment)
10. [Comprehensive Testing Suite](#10-comprehensive-testing-suite)
11. [Project Structure](#11-project-structure)

---

## 1. Project Overview

The **AI Property Assistant for KPK** is designed to understand natural-language property queries in English and Urdu/Roman Urdu (e.g., *"Find a 10 marla house in Peshawar under 3 crore with parking"* or *"What documents do I need before buying a house in KPK?"*).

### Key Highlights
- **Multi-Agent Orchestrator:** LangGraph state machine deterministically extracts query parameters, routes to specialized agents, validates outputs, and synthesizes clean responses.
- **FastMCP Property Server:** Standardized Model Context Protocol (MCP) server providing 5 tools directly interfacing PostgreSQL / SQLite (3,000 synthetic KPK property listings).
- **Domain RAG Retriever:** Chroma vector database indexing regional KPK property procedures, verification checklists, bylaws, and document guides.
- **Real Token Streaming:** FastAPI Server-Sent Events (`text/event-stream`) streaming real token generators consumed seamlessly by React via `ReadableStream` & `TextDecoder`.
- **Interactive React Frontend:** Dark glassmorphic interface with multiline chat (`Enter` to send, `Shift+Enter` for newline), interactive property cards embedded in chat, filter controls, and single property inspection views.

---

## 2. End-to-End System Architecture

```text
                           ┌────────────────────────────────────────────────┐
                           │            React 18 Frontend (Vite)            │
                           │   • Multiline Chat with Embedded Cards (SSE)   │
                           │   • Property Filter Grid & Detailed Views     │
                           └───────────────────────┬────────────────────────┘
                                                   │ HTTP / Server-Sent Events
                                                   ▼
                           ┌────────────────────────────────────────────────┐
                           │          FastAPI Backend (Port 8000)           │
                           │  /api/chat/stream  |  /api/chat  |  /api/props │
                           └───────────────────────┬────────────────────────┘
                                                   │
                                                   ▼
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                     LangGraph State Machine                                      │
│                                                                                                  │
│   [START] ──► parse_request ──► coordinator ──► [Conditional Routing]                            │
│                                                       │                                          │
│         ┌─────────────────────────────────────────────┼───────────────────────────────┐          │
│         ▼                                             ▼                               ▼          │
│  "property_search"                              "document_rag"                  "unsupported"    │
│         ▼                                             ▼                               ▼          │
│  Property Search Agent                         Document Agent                unsupported_request │
│         │                                             │                               │          │
│         ▼                                             ▼                               │          │
│  FastMCP Property Server                       Chroma Retriever                       │          │
│  (get_property, search_properties, etc.)       (Vector Similarity Search)             │          │
│         │                                             │                               │          │
│         ▼                                             ▼                               │          │
│  PostgreSQL / SQLite                           Markdown Docs                          │          │
│  (3,000 KPK Listings)                          (5 Regional Guides)                    │          │
│         │                                             │                               │          │
│         └───────────────────────┬─────────────────────┘                               │          │
│                                 ▼                                                     │          │
│                         validate_results ◄────────────────────────────────────────────┘          │
│                                 │                                                                │
│                                 ▼                                                                │
│                         generate_response ──► [END]                                              │
└──────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. LangGraph Multi-Agent Workflow

The LangGraph workflow manages structured state (`PropertyWorkflowState`) across isolated execution nodes:

```python
class PropertyWorkflowState(TypedDict, total=False):
    user_query: str
    intent: str
    property_id: Optional[str]
    location: Optional[str]
    property_type: Optional[str]
    purpose: Optional[str]
    budget: Optional[float]
    size_marla: Optional[float]
    requirements: List[str]
    selected_agent: str
    tool_results: Optional[str]
    retrieved_documents: Optional[List[str]]
    final_response: str
    error: Optional[str]
```

### Node Lifecycle:
1. **`parse_request`**: Deterministically extracts entity constraints from natural-language queries (property IDs like `KPK-PROP-00003`, cities, localities, budgets like *"2.5 crore"*, sizes like *"10 marla"*, and amenities).
2. **`coordinator`**: Evaluates extracted data and keywords to route dynamically to `property_search`, `document_rag`, or `unsupported`.
3. **`property_search`**: Invokes the Property Search Agent with Gemini Function Calling against FastMCP tools, equipped with a FastMCP fallback if API limits occur.
4. **`document_rag`**: Invokes the Document Agent with Chroma vector similarity search and grounded LLM synthesis with source citations and disclaimer.
5. **`unsupported_request`**: Handles off-topic queries with helpful guidance without making external database or retriever calls.
6. **`validate_results`**: Confirms results are non-empty and well-formed before response synthesis.
7. **`generate_response`**: Prepares the finalized clean markdown response.

---

## 4. FastMCP Server & Database Layer

The backend includes a FastMCP server (`backend/mcp/property_server.py`) exposing 5 standardized tools:

| MCP Tool Name | Arguments | Description |
| :--- | :--- | :--- |
| `search_properties` | `city`, `locality`, `property_type`, `purpose`, `min_price`, `max_price`, `min_size`, `max_size`, `bedrooms`, `bathrooms`, `parking_available`, `limit` | Flexible multi-filter query engine over KPK listings. |
| `get_property` | `property_id` | Looks up exact listing details by unique ID (e.g. `KPK-PROP-00001`). |
| `get_properties_by_city` | `city`, `limit` | Returns properties located in a specific KPK city. |
| `get_properties_by_locality` | `locality`, `limit` | Returns properties in a specific neighborhood/locality. |
| `get_properties_by_budget` | `max_price`, `limit` | Returns properties within a specified maximum budget (in PKR). |

### Dataset & Database:
- **Schema:** 51 attributes per property (including title, size in Marla, area in sqft, price in PKR, bedrooms, bathrooms, parking spaces, utilities, verification status, and lat/long coordinates).
- **Fast Seeding:** Optimized batch ingestion (`df.to_dict(orient="records")`) seeds 3,000 records in < 0.2 seconds.
- **Engine Support:** Transparent support for PostgreSQL (production & Docker) and SQLite (local dev & testing).

---

## 5. RAG Document Pipeline

The RAG pipeline provides grounded legal and procedural guidance for property buyers in Khyber Pakhtunkhwa:

### Knowledge Base Documents:
- `property_buying_guide.md`: Step-by-step transaction walkthrough (Token money, Biyana, Stamp duty, Possession).
- `property_verification.md`: Title search, Arazi Record Center (ARC) checks, PDA/TMA approvals, and physical boundary inspection.
- `property_documents.md`: Detailed breakdown of Fard-e-Malkiat, Sale Deed (Registry/Bayaanama), Mutation (Inteqal), NOC, and NEC.
- `property_types.md`: Distinctions between residential, commercial, agricultural, and mixed-use properties.
- `kpk_property_guidelines.md`: Regional regulatory guidelines, land units (1 Marla = 225 sq ft), and municipal clearance.

### Pipeline Execution:
1. **Document Loading:** `backend/rag/loader.py` reads Markdown files with UTF-8 encoding and metadata preservation.
2. **Chunk Splitting:** `RecursiveCharacterTextSplitter` chunks documents (~800 characters with 150 character overlap).
3. **Vector Embeddings:** Generated via Google Gemini Embeddings (`models/embedding-001` or `text-embedding-004`).
4. **Vector Store:** Chroma vector store persisted in `data/vectorstore`.
5. **Grounded Synthesis:** Summarized by Gemini with source attribution tags (e.g., `• Property Documents Guide (property_documents.md)`) and educational disclaimers.

---

## 6. Frontend UI & Real-Time Streaming

The frontend is a dark glassmorphic React 18 single-page application built with Vite:

- **Chat Experience (`ChatBox.jsx`):**
  - Real-time token streaming via Server-Sent Events (`/api/chat/stream`).
  - Multiline input support (`Enter` to submit, `Shift + Enter` for new lines).
  - Embedded interactive `<PropertyCard>` items rendered directly inside assistant messages when properties are returned.
  - One-click prompt chips for rapid testing.
- **Property Catalog (`PropertyList.jsx` & `PropertyFilters.jsx`):**
  - Multi-column responsive grid with loading skeletons and empty states.
  - Dynamic filters for City, Property Type, Purpose, Max Price, Marla size, Bedrooms, and Parking.
- **Property Inspection View (`PropertyDetails.jsx`):**
  - Comprehensive single-listing detail page (`/properties/:propertyId`) showing price breakdowns, full dimension metrics, amenity checklist (electricity, gas, water, solar, security), and nearby amenities (schools, hospitals, markets, mosques).

---

## 7. API Endpoints Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/chat` | Standard JSON multi-agent chat endpoint via LangGraph. |
| `POST` | `/api/chat/stream` | Real-time Server-Sent Events (SSE) streaming chat endpoint. |
| `GET` | `/api/health` | Backend and database health status check. |
| `GET` | `/api/properties` | List properties with query filtering, sorting, and pagination. |
| `GET` | `/api/properties/{property_id}` | Retrieve full details of a specific property listing. |
| `GET` | `/api/properties/city/{city}` | Retrieve listings within a specific KPK city. |
| `GET` | `/api/properties/locality/{locality}` | Retrieve listings within a specific locality. |

---

## 8. Getting Started & Local Development

### Prerequisites
- Python 3.11+
- Node.js 18+ and npm
- Gemini API Key ([Google AI Studio](https://aistudio.google.com/))

### 1. Clone & Environment Setup
```bash
git clone https://github.com/your-username/AI-Property-Assistant-KPK.git
cd AI-Property-Assistant-KPK

# Create Python virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install backend dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Create a `.env` file in the project root:
```env
GEMINI_API_KEY=your_gemini_api_key_here
GOOGLE_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash
CHROMA_PERSIST_DIRECTORY=data/vectorstore
DATABASE_URL=sqlite:///./data/properties.db
```

### 3. Build Vector Index & Seed Database
```bash
# Ingest 3,000 synthetic properties into the database
python -m backend.database.seed

# Build Chroma vector index from knowledge documents
python -m backend.rag.build_index
```

### 4. Start Backend Server
```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```
- Swagger API Docs: `http://localhost:8000/docs`
- Health Endpoint: `http://localhost:8000/api/health`

### 5. Start Frontend Development Server
```bash
cd frontend
npm install
npm run dev
```
- Web Application: `http://localhost:5173`

---

## 9. Docker Deployment

The entire application (FastAPI Backend, React Frontend, PostgreSQL 16, Chroma Vector Store) can be launched with Docker Compose:

```bash
# 1. Set your Gemini API key
export GEMINI_API_KEY=your_gemini_api_key_here

# 2. Build and launch containers
docker compose up --build -d
```

### Docker Service Architecture:
- **`postgres` (Port 5432):** PostgreSQL 16 with persistent volume `postgres_data`.
- **`backend` (Port 8000):** FastAPI app with LangGraph, FastMCP, and Chroma volume mounts. Automatically seeds 3,000 properties and builds RAG vectorstore upon initial startup.
- **`frontend` (Port 3000 / 80):** Production Nginx container serving optimized React SPA assets with reverse proxy to backend `/api/`.

```bash
# To view container logs:
docker compose logs -f

# To stop containers:
docker compose down
```

---

## 10. Comprehensive Testing Suite

The repository contains 70 automated tests covering all components:

| Test Module | Tests | Description |
| :--- | :---: | :--- |
| `tests/test_database.py` | 5 | Database connection, schema verification, 3,000 record count, and query validation. |
| `tests/test_api.py` | 12 | FastAPI REST endpoints, filtering by city/type/budget, and ID lookups. |
| `tests/test_mcp.py` | 10 | FastMCP tool invocation, multi-filter queries, and result formatting. |
| `tests/test_agents.py` | 8 | Property Search Agent tool binding, natural-language parsing, and error safety. |
| `tests/test_rag.py` | 11 | Document loading, chunking, Chroma embeddings, and Document Agent grounding. |
| `tests/test_workflow.py` | 13 | LangGraph graph compilation, state validation, and coordinator conditional routing. |
| `tests/test_integration.py` | 11 | End-to-end integration: health checks, search queries, specific ID lookups, not-found behavior, RAG source citations, and SSE streaming. |
| **Total** | **70** | **All 70 tests passing with 0 errors.** |

### Running the Test Suite:
```bash
# Run all tests
pytest -v

# Run only integration tests
pytest tests/test_integration.py -v
```

---

## 11. Project Structure

```text
AI-Property-Assistant-KPK/
├── README.md
├── pytest.ini
├── requirements.txt
├── docker-compose.yml
├── .dockerignore
├── .gitignore
├── .env.example
│
├── data/
│   ├── properties.db
│   ├── raw/
│   │   └── kpk_property_dataset_synthetic_3000.csv
│   └── vectorstore/
│
├── documents/
│   └── knowledge_base/
│       ├── property_buying_guide.md
│       ├── property_verification.md
│       ├── property_documents.md
│       ├── property_types.md
│       └── kpk_property_guidelines.md
│
├── backend/
│   ├── Dockerfile
│   ├── main.py
│   ├── config.py
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── property_agent.py
│   │   └── document_agent.py
│   ├── rag/
│   │   ├── __init__.py
│   │   ├── loader.py
│   │   ├── vectorstore.py
│   │   ├── retriever.py
│   │   └── build_index.py
│   ├── workflows/
│   │   ├── __init__.py
│   │   ├── state.py
│   │   ├── nodes.py
│   │   ├── graph.py
│   │   └── streaming.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── schemas.py
│   │   └── routes/
│   │       ├── __init__.py
│   │       ├── properties.py
│   │       └── chat.py
│   ├── database/
│   │   ├── __init__.py
│   │   ├── connection.py
│   │   ├── models.py
│   │   └── seed.py
│   └── mcp/
│       ├── __init__.py
│       └── property_server.py
│
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   ├── vite.config.js
│   ├── index.html
│   ├── .env.example
│   └── src/
│       ├── App.jsx
│       ├── index.css
│       ├── main.jsx
│       ├── components/
│       │   ├── ChatBox.jsx
│       │   ├── PropertyCard.jsx
│       │   ├── PropertyList.jsx
│       │   └── PropertyFilters.jsx
│       ├── pages/
│       │   ├── Home.jsx
│       │   └── PropertyDetails.jsx
│       └── services/
│           └── api.js
│
└── tests/
    ├── test_database.py
    ├── test_api.py
    ├── test_mcp.py
    ├── test_agents.py
    ├── test_rag.py
    ├── test_workflow.py
    └── test_integration.py
```

---

## 12. Synthetic Data Disclaimer
The property dataset (`kpk_property_dataset_synthetic_3000.csv`) containing 3,000 property records and the associated guidance documents are synthetic and generated for educational and software engineering demonstrations. All prices, localities, contacts, and verification details are practice mock records.
