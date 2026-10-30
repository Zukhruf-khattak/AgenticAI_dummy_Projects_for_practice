# Frontend README
# Multi-Agent Research Assistant — Frontend

## Overview

React + Vite + TypeScript + Tailwind CSS frontend for the Multi-Agent Research Assistant.

## Architecture

```
src/
├── components/
│   ├── common/         → Shared UI components (Sidebar, Header, StatusBadge, etc.)
│   ├── research/       → Research-specific components (ResearchCard, etc.)
│   ├── agents/         → Agent visualization (AgentTimeline, etc.)
│   └── sources/        → Source display components (Phase 5+)
│
├── pages/
│   ├── Dashboard/      → Main dashboard with search input
│   ├── ResearchDetails/→ Live research progress + final report
│   ├── History/        → All research sessions
│   └── Settings/       → App configuration
│
├── services/
│   ├── api/client.ts   → Centralized axios instance with auth interceptor
│   ├── researchService.ts → Research API calls + SSE streaming
│   └── authService.ts  → Authentication API calls
│
├── types/index.ts      → Shared TypeScript types (mirrors backend Pydantic schemas)
├── App.tsx             → Root component with routing + sidebar layout
└── main.tsx            → React entry point
```

## Setup

```bash
npm install
cp .env.example .env.local
# Edit .env.local if backend URL is different
```

## Running

```bash
npm run dev
```

Frontend: http://localhost:5173

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `VITE_API_URL` | `http://localhost:8000` | Backend API URL |

## Design System

- **Colors**: Custom Tailwind palette (primary-*, surface-*, status-*)
- **Typography**: Inter (body) + JetBrains Mono (code)
- **Components**: Custom Tailwind component classes in `src/index.css`
- **Dark mode**: Default dark theme (no light mode toggle in Phase 1)

## Key Components

| Component | Purpose |
|-----------|---------|
| `Sidebar` | Collapsible navigation |
| `Header` | Page title + API health indicator |
| `StatusBadge` | Color-coded research status |
| `AgentTimeline` | Real-time agent event display |
| `ResearchCard` | Research session summary card |
| `LoadingSpinner` | Animated loading indicator |
| `EmptyState` | Zero-data state display |

## Real-time Updates

Research progress is streamed using Server-Sent Events (SSE):

```typescript
const stream = researchService.streamEvents(sessionId, (event) => {
  // event: { agent, status, message, timestamp }
  setEvents(prev => [...prev, event]);
});

// Cleanup on unmount
return () => stream.close();
```

## Build

```bash
npm run build    # Production build → dist/
npm run preview  # Preview production build
```

## Phase Status

| Phase | Status | Description |
|-------|--------|-------------|
| Phase 1 | ✅ Done | Foundation, routing, components, SSE stub |
| Phase 9 | Pending | Full UI with auth, real agent data, report renderer |
