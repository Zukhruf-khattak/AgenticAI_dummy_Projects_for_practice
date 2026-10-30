"""
app/graph/workflow.py — LangGraph Workflow Assembler
=====================================================
Constructs and compiles the multi-agent StateGraph with all 6 specialized agents,
edges, conditional quality checks, and loop safety bounds.
"""

import logging
from langgraph.graph import StateGraph, START, END

from app.graph.state import ResearchState
from app.graph.nodes import (
    planner_node,
    researcher_node,
    analyzer_node,
    fact_checker_node,
    writer_node,
    reviewer_node,
)
from app.graph.edges import (
    route_after_fact_checker,
    route_after_reviewer,
)

logger = logging.getLogger(__name__)


def build_research_graph():
    """
    Construct and compile the full Multi-Agent Research Assistant workflow graph.
    
    Graph Topology:
        START -> planner -> researcher -> analyzer -> fact_checker
              -> [quality_router] -> writer -> reviewer
              -> [reviewer_router] -> END
    """
    graph = StateGraph(ResearchState)
    
    # 1. Register all agent execution nodes
    graph.add_node("planner", planner_node)
    graph.add_node("researcher", researcher_node)
    graph.add_node("evidence_analyzer", analyzer_node)
    graph.add_node("fact_checker", fact_checker_node)
    graph.add_node("writer", writer_node)
    graph.add_node("reviewer", reviewer_node)
    
    # 2. Linear edges
    graph.add_edge(START, "planner")
    graph.add_edge("planner", "researcher")
    graph.add_edge("researcher", "evidence_analyzer")
    graph.add_edge("evidence_analyzer", "fact_checker")
    
    # 3. Conditional routing after fact-checking
    graph.add_conditional_edges(
        "fact_checker",
        route_after_fact_checker,
        {
            "writer": "writer",
            "researcher": "researcher",
        },
    )
    
    # 4. Routing from writer to reviewer
    graph.add_edge("writer", "reviewer")
    
    # 5. Conditional routing after reviewer
    graph.add_conditional_edges(
        "reviewer",
        route_after_reviewer,
        {
            END: END,
            "writer": "writer",
        },
    )
    
    return graph.compile()


# Compile global workflow runner
research_graph = build_research_graph()
