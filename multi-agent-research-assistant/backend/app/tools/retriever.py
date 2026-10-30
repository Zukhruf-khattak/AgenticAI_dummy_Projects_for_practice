"""
app/tools/retriever.py — Document Retriever Tool
=================================================
Retrieves relevant context chunks from uploaded documents (PDF, DOCX, TXT)
using the vector store for Retrieval-Augmented Generation (RAG).
"""

import logging
from typing import Optional
from app.rag.vector_store import get_vector_store

logger = logging.getLogger(__name__)


async def retrieve_document_context(
    query: str,
    document_ids: Optional[list[str]] = None,
    top_k: int = 4,
) -> list[dict]:
    """
    Retrieve semantically relevant chunks from uploaded documents.
    
    Args:
        query: The search query or subtask question.
        document_ids: Optional filter to restrict search to specific documents.
        top_k: Maximum number of chunks to return.
        
    Returns:
        list[dict]: List of matched chunks with content, score, and metadata.
    """
    if not document_ids:
        return []
    
    vector_store = get_vector_store()
    results = await vector_store.search(
        query=query,
        document_ids=document_ids,
        top_k=top_k,
    )
    
    logger.info(
        "Retrieved document chunks for query",
        extra={"query": query[:60], "num_results": len(results), "doc_ids": document_ids}
    )
    return results
