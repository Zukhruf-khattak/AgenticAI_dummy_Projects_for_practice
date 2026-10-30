"""
backend/tests/test_agents.py — Unit Tests for All 6 Specialized Agents
=====================================================================
Validates that Planner, Researcher, Evidence Analyzer, Fact Checker,
Writer, and Reviewer return valid Pydantic models with correct fields.
"""

import pytest
from app.agents.planner import plan_research
from app.agents.researcher import execute_research
from app.agents.evidence_analyzer import analyze_evidence
from app.agents.fact_checker import check_facts
from app.agents.writer import write_report
from app.agents.reviewer import review_report

from app.schemas.agent_outputs import (
    ResearchPlan,
    SourceAnalysisResult,
    FactCheckResult,
    ResearchSynthesis,
    ReviewAssessment,
)


@pytest.mark.asyncio
async def test_planner_agent():
    """Test that Planner Agent generates a valid ResearchPlan."""
    plan = await plan_research(
        query="Impact of quantum computing on modern cryptography",
        depth="standard",
    )
    assert isinstance(plan, ResearchPlan)
    assert len(plan.goal) > 5
    assert len(plan.key_themes) >= 1
    assert len(plan.search_queries) >= 1
    assert plan.estimated_sources_needed >= 2
    assert plan.depth == "standard"


@pytest.mark.asyncio
async def test_researcher_agent():
    """Test that Researcher Agent executes search queries and returns sources."""
    plan = await plan_research("Autonomous AI agents benchmark", depth="quick")
    sources = await execute_research(plan=plan)
    assert isinstance(sources, list)
    assert len(sources) >= 1
    for s in sources:
        assert "title" in s
        assert "url" in s
        assert "domain" in s
        assert "relevance_score" in s


@pytest.mark.asyncio
async def test_evidence_analyzer_agent():
    """Test that Evidence Analyzer returns SourceAnalysisResult with extracted facts."""
    plan = await plan_research("Renewable energy grid integration", depth="quick")
    raw_sources = await execute_research(plan=plan)
    analysis = await analyze_evidence(plan=plan, raw_sources=raw_sources)
    assert isinstance(analysis, SourceAnalysisResult)
    assert len(analysis.analyzed_sources) > 0
    assert analysis.has_sufficient_evidence in (True, False)
    for src in analysis.analyzed_sources:
        assert 0.0 <= src.relevance_score <= 1.0
        assert 0.0 <= src.credibility_score <= 1.0
        assert len(src.summary) > 0


@pytest.mark.asyncio
async def test_fact_checker_agent():
    """Test that Fact Checker Agent verifies claims across sources."""
    plan = await plan_research("CRISPR gene editing therapeutics", depth="quick")
    raw_sources = await execute_research(plan=plan)
    analysis = await analyze_evidence(plan=plan, raw_sources=raw_sources)
    fact_check = await check_facts(analysis=analysis, research_query=plan.goal)
    
    assert isinstance(fact_check, FactCheckResult)
    assert 0 <= fact_check.overall_accuracy_score <= 100
    assert len(fact_check.claims) > 0
    for claim in fact_check.claims:
        assert claim.status in ("verified", "contradicted", "disputed", "unverified")
        assert len(claim.reasoning) > 0


@pytest.mark.asyncio
async def test_writer_agent():
    """Test that Writer Agent generates structured ResearchSynthesis with sections and citations."""
    plan = await plan_research("Solid state battery commercialization", depth="quick")
    raw_sources = await execute_research(plan=plan)
    analysis = await analyze_evidence(plan=plan, raw_sources=raw_sources)
    fact_check = await check_facts(analysis=analysis, research_query=plan.goal)
    
    report = await write_report(plan=plan, analysis=analysis, fact_check=fact_check)
    assert isinstance(report, ResearchSynthesis)
    assert len(report.title) > 0
    assert len(report.executive_summary) > 20
    assert len(report.sections) >= 1
    assert len(report.key_takeaways) >= 2
    assert 0.0 <= report.confidence_score <= 1.0


@pytest.mark.asyncio
async def test_reviewer_agent():
    """Test that Reviewer Agent audits report quality and provides ReviewAssessment."""
    plan = await plan_research("Fusion energy breakthroughs", depth="quick")
    raw_sources = await execute_research(plan=plan)
    analysis = await analyze_evidence(plan=plan, raw_sources=raw_sources)
    fact_check = await check_facts(analysis=analysis, research_query=plan.goal)
    report = await write_report(plan=plan, analysis=analysis, fact_check=fact_check)
    
    review = await review_report(plan=plan, report=report)
    assert isinstance(review, ReviewAssessment)
    assert 0 <= review.quality_score <= 100
    assert 0 <= review.factual_consistency_score <= 100
    assert isinstance(review.is_approved, bool)
