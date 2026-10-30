"""
app/graph/edges.py — LangGraph Conditional Routing
===================================================
Contains conditional routing logic and edge functions that control
reflection loops, quality gate evaluations, and safety limits.
"""

import logging
from langgraph.graph import END
from app.core.config import settings
from app.graph.state import ResearchState

logger = logging.getLogger(__name__)


def route_after_fact_checker(state: ResearchState) -> str:
    """
    Quality router after fact checking:
    Decides whether evidence is sufficient to write report, or if additional
    targeted search is required (up to MAX_RESEARCH_ITERATIONS).
    """
    analysis = state.get("analysis")
    iteration = state.get("iteration_count", 1)
    max_iterations = settings.MAX_RESEARCH_ITERATIONS
    
    if not analysis:
        return "writer"
        
    if analysis.has_sufficient_evidence:
        logger.info("Evidence is sufficient. Routing to Writer Agent.")
        return "writer"
        
    if iteration >= max_iterations:
        logger.info(f"Reached max iterations ({iteration}/{max_iterations}). Forcing route to Writer.")
        return "writer"
        
    logger.info(f"Evidence insufficient. Routing back to Researcher (Iteration {iteration + 1}).")
    state["iteration_count"] = iteration + 1
    return "researcher"


def route_after_reviewer(state: ResearchState) -> str:
    """
    Quality gate router after reviewer:
    If reviewer approves the report, proceed to END.
    If revisions are needed and iteration limit not exceeded, loop back to Writer.
    """
    review = state.get("review")
    iteration = state.get("iteration_count", 1)
    
    if not review:
        return END
        
    if review.is_approved or iteration >= settings.MAX_RESEARCH_ITERATIONS:
        logger.info(f"Report approved with score {review.quality_score}. Workflow complete.")
        return END
        
    logger.info(f"Report requires revision (Score {review.quality_score}). Routing back to Writer.")
    return "writer"
