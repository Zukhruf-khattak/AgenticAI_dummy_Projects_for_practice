"""
app/graph/state.py — LangGraph Research State
==============================================
Defines the typed state dictionary shared and mutated across all agent nodes
in the LangGraph multi-agent research workflow.
"""

from typing import Annotated, Any, Optional, TypedDict
from app.schemas.agent_outputs import (
    FactCheckResult,
    ResearchPlan,
    ResearchSynthesis,
    ReviewAssessment,
    SourceAnalysisResult,
)


def merge_list(existing: list, new_items: list) -> list:
    """Helper reducer to append new items to an existing list in state."""
    if existing is None:
        return list(new_items or [])
    if new_items is None:
        return list(existing)
    return list(existing) + list(new_items)


class ResearchState(TypedDict, total=False):
    """
    Complete state dictionary flowing through the LangGraph workflow.
    """
    session_id: str
    query: str
    depth: str
    document_ids: list[str]
    
    # Agent structured outputs
    plan: Optional[ResearchPlan]
    raw_sources: list[dict]
    analysis: Optional[SourceAnalysisResult]
    fact_check: Optional[FactCheckResult]
    report: Optional[ResearchSynthesis]
    review: Optional[ReviewAssessment]
    
    # Workflow control
    iteration_count: int
    status: str
    current_agent: str
    progress: int
    error: Optional[str]
    
    # Synthesized outputs & audit trail
    agent_events: Annotated[list[dict], merge_list]
    final_markdown_report: Optional[str]
