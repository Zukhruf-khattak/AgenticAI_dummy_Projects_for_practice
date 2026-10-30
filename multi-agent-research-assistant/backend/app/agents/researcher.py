"""
app/agents/researcher.py — Web & Document Researcher Agent
===========================================================
Executes search queries defined in the research plan, queries the RAG vector
store for uploaded document context, and aggregates candidate sources.
"""

import logging
from typing import Optional
from app.schemas.agent_outputs import ResearchPlan
from app.tools.search import search_web
from app.tools.retriever import retrieve_document_context

logger = logging.getLogger(__name__)


async def execute_research(
    plan: ResearchPlan,
    document_ids: Optional[list[str]] = None,
    iteration: int = 1,
) -> list[dict]:
    """
    Execute searches for all queries in the plan and retrieve relevant document chunks.
    
    Returns:
        list[dict]: Unified list of raw source materials.
    """
    logger.info(
        "Executing Researcher Agent",
        extra={"num_queries": len(plan.search_queries), "iteration": iteration}
    )
    
    collected_sources: list[dict] = []
    seen_urls = set()
    
    # 1. Search web for each planned query
    for sq in plan.search_queries:
        try:
            results = await search_web(
                query=sq.query,
                max_results=3,
                target_domains=sq.target_domains,
            )
            for res in results:
                url = res.get("url", "")
                if url and url not in seen_urls:
                    seen_urls.add(url)
                    collected_sources.append({
                        "title": res.get("title", "Web Source"),
                        "url": url,
                        "domain": res.get("domain", "web"),
                        "content": res.get("snippet", ""),
                        "relevance_score": float(res.get("score", 0.8)),
                        "source_type": "web",
                        "intent_addressed": sq.intent,
                    })
        except Exception as e:
            logger.error(f"Failed search query '{sq.query}': {e}")
            
    # 2. Retrieve context from user-uploaded documents (RAG)
    if document_ids:
        try:
            doc_chunks = await retrieve_document_context(
                query=plan.goal,
                document_ids=document_ids,
                top_k=4,
            )
            for chunk in doc_chunks:
                doc_id = chunk.get("doc_id", "doc")
                chunk_id = chunk.get("chunk_id", doc_id)
                collected_sources.append({
                    "title": f"Internal Document [{doc_id}]",
                    "url": f"document://{chunk_id}",
                    "domain": "internal-document",
                    "content": chunk.get("text", ""),
                    "relevance_score": min(1.0, float(chunk.get("score", 0.9)) + 0.1),
                    "source_type": "document",
                    "intent_addressed": "Internal Grounding Context",
                })
        except Exception as e:
            logger.error(f"Failed document RAG retrieval: {e}")
            
    logger.info(f"Researcher collected {len(collected_sources)} unique sources.")
    return collected_sources
