"""
app/graph/nodes.py — LangGraph Agent Execution Nodes
=====================================================
Contains asynchronous node functions corresponding to each agent step.
Each node executes its specialized agent, records progress events,
and produces state updates.
"""

import datetime
import logging
from typing import Any
from app.agents.evidence_analyzer import analyze_evidence
from app.agents.fact_checker import check_facts
from app.agents.planner import plan_research
from app.agents.researcher import execute_research
from app.agents.reviewer import review_report
from app.agents.writer import write_report
from app.graph.state import ResearchState

logger = logging.getLogger(__name__)


def _make_event(agent: str, status: str, message: str, metadata: dict = None) -> dict:
    """Helper to construct standard agent events for SSE streaming and timeline."""
    return {
        "agent": agent,
        "status": status,
        "message": message,
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "metadata": metadata or {},
    }


async def planner_node(state: ResearchState) -> dict[str, Any]:
    """Node 1: Plan research strategy and generate targeted queries."""
    query = state.get("query", "")
    depth = state.get("depth", "standard")
    
    events = [_make_event("planner", "running", f"Deconstructing research topic: '{query[:60]}' into subtasks...")]
    
    plan = await plan_research(query=query, depth=depth)
    
    events.append(
        _make_event(
            "planner",
            "completed",
            f"Generated {len(plan.search_queries)} search queries across {len(plan.key_themes)} research themes.",
            metadata={"goal": plan.goal, "queries_count": len(plan.search_queries)},
        )
    )
    
    return {
        "plan": plan,
        "current_agent": "planner",
        "status": "planning",
        "progress": 15,
        "agent_events": events,
    }


async def researcher_node(state: ResearchState) -> dict[str, Any]:
    """Node 2: Search web and retrieve document context."""
    plan = state.get("plan")
    doc_ids = state.get("document_ids", [])
    iteration = state.get("iteration_count", 1)
    
    events = [_make_event("researcher", "running", f"Executing web search queries and gathering sources (Iter {iteration})...")]
    
    raw_sources = await execute_research(
        plan=plan,
        document_ids=doc_ids,
        iteration=iteration,
    )
    
    events.append(
        _make_event(
            "researcher",
            "completed",
            f"Retrieved and indexed {len(raw_sources)} unique source materials.",
            metadata={"sources_count": len(raw_sources)},
        )
    )
    
    return {
        "raw_sources": raw_sources,
        "current_agent": "researcher",
        "status": "researching",
        "progress": 35,
        "agent_events": events,
    }


async def analyzer_node(state: ResearchState) -> dict[str, Any]:
    """Node 3: Analyze source credibility and extract atomic facts."""
    plan = state.get("plan")
    raw_sources = state.get("raw_sources", [])
    
    events = [_make_event("evidence_analyzer", "running", f"Assessing credibility and relevance of {len(raw_sources)} sources...")]
    
    analysis = await analyze_evidence(plan=plan, raw_sources=raw_sources)
    
    events.append(
        _make_event(
            "evidence_analyzer",
            "completed",
            f"Extracted {sum(len(s.key_facts) for s in analysis.analyzed_sources)} atomic facts. Sufficiency: {analysis.has_sufficient_evidence}.",
            metadata={"coverage": analysis.overall_coverage_assessment[:100]},
        )
    )
    
    return {
        "analysis": analysis,
        "current_agent": "evidence_analyzer",
        "status": "analyzing",
        "progress": 55,
        "agent_events": events,
    }


async def fact_checker_node(state: ResearchState) -> dict[str, Any]:
    """Node 4: Cross-reference facts, verify claims, flag contradictions."""
    analysis = state.get("analysis")
    query = state.get("query", "")
    
    events = [_make_event("fact_checker", "running", "Cross-referencing factual claims across independent sources...")]
    
    fact_check = await check_facts(analysis=analysis, research_query=query)
    
    events.append(
        _make_event(
            "fact_checker",
            "completed",
            f"Verified {len(fact_check.claims)} claims with an overall accuracy score of {fact_check.overall_accuracy_score}%.",
            metadata={"accuracy_score": fact_check.overall_accuracy_score},
        )
    )
    
    return {
        "fact_check": fact_check,
        "current_agent": "fact_checker",
        "status": "fact_checking",
        "progress": 70,
        "agent_events": events,
    }


async def writer_node(state: ResearchState) -> dict[str, Any]:
    """Node 5: Synthesize verified findings into full markdown research report."""
    plan = state.get("plan")
    analysis = state.get("analysis")
    fact_check = state.get("fact_check")
    review = state.get("review")
    
    revision_feedback = review.revision_instructions if review and not review.is_approved else None
    
    events = [_make_event("writer", "running", "Drafting structured research report with citations and executive summary...")]
    
    report = await write_report(
        plan=plan,
        analysis=analysis,
        fact_check=fact_check,
        revision_feedback=revision_feedback,
    )
    
    # Render complete Markdown document
    sections_md = "\n\n".join([f"## {sec.heading}\n\n{sec.content}" for sec in report.sections])
    takeaways_md = "\n".join([f"- {t}" for t in report.key_takeaways])
    limitations_md = "\n".join([f"- {l}" for l in report.limitations])
    sources_md = "\n".join([
        f"{i+1}. [{s.title}]({s.url}) — *{s.domain}* (Relevance: {int(s.relevance_score*100)}%)"
        for i, s in enumerate(analysis.analyzed_sources)
    ])
    
    full_md = (
        f"# {report.title}\n\n"
        f"**Confidence Score:** {int(report.confidence_score * 100)}% | **Methodology:** {report.methodology}\n\n"
        f"---\n\n"
        f"## Executive Summary\n\n{report.executive_summary}\n\n"
        f"---\n\n"
        f"{sections_md}\n\n"
        f"---\n\n"
        f"## Key Takeaways\n\n{takeaways_md}\n\n"
        f"## Limitations & Gaps\n\n{limitations_md}\n\n"
        f"---\n\n"
        f"## Sources & References\n\n{sources_md}\n"
    )
    
    events.append(
        _make_event(
            "writer",
            "completed",
            f"Drafted '{report.title}' across {len(report.sections)} sections ({len(full_md.split())} words).",
            metadata={"sections_count": len(report.sections)},
        )
    )
    
    return {
        "report": report,
        "final_markdown_report": full_md,
        "current_agent": "writer",
        "status": "writing",
        "progress": 85,
        "agent_events": events,
    }


async def reviewer_node(state: ResearchState) -> dict[str, Any]:
    """Node 6: Final quality audit and publication sign-off."""
    plan = state.get("plan")
    report = state.get("report")
    
    events = [_make_event("reviewer", "running", "Auditing drafted report for factual consistency, rigor, and completeness...")]
    
    review = await review_report(plan=plan, report=report)
    
    events.append(
        _make_event(
            "reviewer",
            "completed",
            f"Quality Audit Complete. Score: {review.quality_score}/100. Status: {'Approved' if review.is_approved else 'Needs Revision'}.",
            metadata={"quality_score": review.quality_score, "approved": review.is_approved},
        )
    )
    
    return {
        "review": review,
        "current_agent": "reviewer",
        "status": "completed" if review.is_approved else "reviewing",
        "progress": 100,
        "agent_events": events,
    }
