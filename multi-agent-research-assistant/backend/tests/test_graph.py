"""
backend/tests/test_graph.py — Tests for LangGraph Workflow & State Transitions
==============================================================================
Validates that the compiled StateGraph executes sequentially through all nodes,
updates state correctly, and terminates at END.
"""

import pytest
from app.graph.state import ResearchState
from app.graph.workflow import research_graph, build_research_graph


def test_graph_compilation():
    """Verify that the LangGraph StateGraph compiles without errors."""
    graph = build_research_graph()
    assert graph is not None


@pytest.mark.asyncio
async def test_full_graph_execution():
    """Execute the full LangGraph workflow and verify end-to-end state transitions."""
    initial_state: ResearchState = {
        "session_id": "test-session-123",
        "query": "Impact of LLMs on automated code generation",
        "depth": "quick",
        "document_ids": [],
        "plan": None,
        "raw_sources": [],
        "analysis": None,
        "fact_check": None,
        "report": None,
        "review": None,
        "iteration_count": 1,
        "status": "queued",
        "current_agent": "planner",
        "progress": 0,
        "error": None,
        "agent_events": [],
        "final_markdown_report": None,
    }
    
    final_state = await research_graph.ainvoke(initial_state)
    
    # Assert that all 6 agent stages executed and populated state
    assert final_state.get("plan") is not None
    assert len(final_state.get("raw_sources", [])) > 0
    assert final_state.get("analysis") is not None
    assert final_state.get("fact_check") is not None
    assert final_state.get("report") is not None
    assert final_state.get("review") is not None
    assert final_state.get("final_markdown_report") is not None
    assert final_state.get("progress") == 100
    assert final_state.get("status") in ("completed", "reviewing")
    assert len(final_state.get("agent_events", [])) >= 6
