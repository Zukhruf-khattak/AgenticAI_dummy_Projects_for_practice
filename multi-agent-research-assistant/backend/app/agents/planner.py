"""
app/agents/planner.py — Research Planner Agent
==============================================
Deconstructs complex research questions into structured subtasks,
key themes, and targeted search queries with clear search intents.
"""

import logging
from typing import Optional
from app.agents.llm_factory import invoke_structured_agent
from app.schemas.agent_outputs import (
    ResearchPlan,
    SearchPriority,
    SearchQuery,
)

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are the Senior Research Planning Agent for an elite multi-agent AI research system.
Your mission is to decompose the user's research query into an exhaustive, rigorous research plan.
Formulate targeted search queries covering core facts, statistical data, historical context, comparative benchmarks, and counterarguments.
Always produce a valid JSON matching the ResearchPlan schema."""


async def plan_research(
    query: str,
    depth: str = "standard",
    document_context: Optional[str] = None,
) -> ResearchPlan:
    """
    Generate a structured ResearchPlan for the given query.
    """
    logger.info("Executing Planner Agent", extra={"query": query[:80], "depth": depth})
    
    user_prompt = f"Research Query: {query}\nTarget Depth: {depth}\n"
    if document_context:
        user_prompt += f"\nAttached Document Context Summary:\n{document_context[:1000]}\n"
        
    def _fallback() -> ResearchPlan:
        # Generate domain-relevant search queries based on the research query
        themes = [
            f"Core fundamentals and overview of {query}",
            f"Key metrics, statistical trends, and impact analysis of {query}",
            f"Comparative analysis, challenges, and future outlook of {query}",
        ]
        
        queries = [
            SearchQuery(
                query=f"{query} overview key developments data 2024 2026",
                intent=f"Gather core statistical baseline and recent advancements regarding {query}",
                priority=SearchPriority.HIGH,
                target_domains=["arxiv.org", "reuters.com", "techcrunch.com"],
            ),
            SearchQuery(
                query=f"{query} benchmark analysis report findings",
                intent=f"Identify empirical metrics, market shifts, and expert consensus on {query}",
                priority=SearchPriority.HIGH,
                target_domains=["bloomberg.com", "nature.com"],
            ),
            SearchQuery(
                query=f"{query} challenges controversies future projections",
                intent=f"Analyze counter-arguments, obstacles, and risk factors related to {query}",
                priority=SearchPriority.MEDIUM,
                target_domains=["github.blog", "mit.edu"],
            ),
        ]
        
        if depth == "deep":
            queries.append(
                SearchQuery(
                    query=f"{query} policy regulatory economic implications",
                    intent=f"Evaluate regulatory, economic, and institutional dimensions of {query}",
                    priority=SearchPriority.MEDIUM,
                    target_domains=[],
                )
            )
            
        return ResearchPlan(
            goal=f"Conduct a comprehensive, multi-perspective empirical investigation into: {query}",
            key_themes=themes,
            search_queries=queries,
            estimated_sources_needed=6 if depth == "deep" else 4,
            depth=depth if depth in ("quick", "standard", "deep") else "standard",
            methodology_notes="Cross-reference academic publications, industry benchmarks, and verified news reports.",
        )

    return await invoke_structured_agent(
        schema=ResearchPlan,
        user_prompt=user_prompt,
        system_prompt=SYSTEM_PROMPT,
        fallback_generator=_fallback,
    )
