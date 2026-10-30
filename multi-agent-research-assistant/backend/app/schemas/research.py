"""
app/schemas/research.py — Research Session Schemas
===================================================
Pydantic models for research session endpoints.

These schemas define the contract between the frontend and backend.
The frontend TypeScript types (src/types/research.ts) are generated
from these schemas to keep both sides in sync.

ResearchStatus values and their meaning:
    queued          → Session created, waiting to start
    planning        → Planner agent is analyzing the question
    researching     → Research agent is searching web sources
    analyzing       → Evidence analyzer is processing sources
    fact_checking   → Fact checker is verifying claims
    writing         → Writer agent is generating the report
    reviewing       → Final reviewer is checking report quality
    completed       → Research finished, report available
    failed          → An unrecoverable error occurred

The status transitions form a directed graph (enforced by LangGraph in Phase 3).
"""

from enum import Enum
from typing import Any

from pydantic import BaseModel, field_validator


class ResearchStatus(str, Enum):
    """
    Enumeration of all possible research session statuses.
    
    Using str + Enum ensures:
    - Values are valid strings (JSON serializable)
    - Only defined values are accepted (validated by Pydantic)
    - IDE autocomplete works
    """
    QUEUED = "queued"
    PLANNING = "planning"
    RESEARCHING = "researching"
    ANALYZING = "analyzing"
    FACT_CHECKING = "fact_checking"
    WRITING = "writing"
    REVIEWING = "reviewing"
    COMPLETED = "completed"
    FAILED = "failed"


class ResearchDepth(str, Enum):
    """Research depth levels that control agent behavior."""
    QUICK = "quick"       # Fewer sources, faster (good for quick overviews)
    STANDARD = "standard" # Default: balanced depth and speed
    DEEP = "deep"         # More iterations, more sources (for thorough research)


class ResearchCreateRequest(BaseModel):
    """Request body for POST /api/v1/research."""
    query: str
    depth: ResearchDepth = ResearchDepth.STANDARD
    # document_ids: list of previously uploaded document IDs to include in RAG
    document_ids: list[str] = []

    @field_validator("query")
    @classmethod
    def validate_query(cls, v: str) -> str:
        """
        Validate the research query.
        
        Security note: This is also where prompt injection awareness begins.
        We validate that the query is a reasonable research question, not a
        system command. The agents will treat this as a user query, not
        as a system instruction.
        """
        v = v.strip()
        if not v:
            raise ValueError("Research query cannot be empty")
        if len(v) < 10:
            raise ValueError("Research query must be at least 10 characters")
        if len(v) > 2000:
            raise ValueError("Research query must be under 2000 characters")
        return v


class AgentEventSchema(BaseModel):
    """
    Schema for real-time agent activity events streamed via SSE.
    
    Every time an agent changes state, it emits one of these events.
    The frontend consumes these to update the progress timeline.
    """
    agent: str           # Agent name: "planner", "researcher", "fact_checker", etc.
    status: str          # "started" | "running" | "completed" | "failed"
    message: str         # Human-readable status message for the UI
    timestamp: str       # ISO 8601 UTC timestamp
    metadata: dict[str, Any] = {}  # Optional extra data (sources found, etc.)


class ResearchSessionResponse(BaseModel):
    """Response schema for a research session."""
    id: str
    query: str
    status: str = "queued"
    progress: int = 0           # 0-100 percentage
    created_at: str
    completed_at: str | None = None
    current_agent: str | None = None
    sources_found: int = 0
    message: str | None = None  # Informational (Phase 1 placeholder)


class ResearchStatusResponse(BaseModel):
    """Lightweight status-only response for polling."""
    id: str
    status: str
    progress: int
    current_agent: str | None = None
    sources_found: int = 0
    error: str | None = None


class ResearchListResponse(BaseModel):
    """Response for listing multiple research sessions."""
    sessions: list[ResearchSessionResponse]
    total: int
