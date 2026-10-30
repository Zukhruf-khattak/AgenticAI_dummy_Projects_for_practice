"""
app/rag/vector_store.py — Vector Store Interface & Implementation
==================================================================
Manages document embeddings and cosine similarity search for RAG.
Provides in-memory vector storage with pgvector-ready abstractions.
"""

import logging
import math
from typing import Optional
from app.rag.embeddings import get_embeddings

logger = logging.getLogger(__name__)


class VectorStore:
    """In-memory vector store with cosine similarity ranking."""
    
    def __init__(self):
        # Format: list of { "id": str, "doc_id": str, "text": str, "vector": list[float], "metadata": dict }
        self._records: list[dict] = []
        
    async def add_document_chunks(
        self,
        document_id: str,
        chunks: list[dict],
    ) -> int:
        """
        Embed and index document chunks.
        
        Args:
            document_id: The unique ID of the parent document.
            chunks: List of chunk dicts from chunker.py.
            
        Returns:
            int: Number of chunks indexed.
        """
        if not chunks:
            return 0
            
        texts = [c["text"] for c in chunks]
        vectors = await get_embeddings(texts)
        
        count = 0
        for chunk, vector in zip(chunks, vectors):
            record = {
                "id": f"{document_id}_{chunk.get('chunk_index', count)}",
                "doc_id": document_id,
                "text": chunk["text"],
                "vector": vector,
                "metadata": chunk.get("metadata", {}),
            }
            self._records.append(record)
            count += 1
            
        logger.info(f"Indexed {count} chunks for document {document_id}")
        return count
        
    async def search(
        self,
        query: str,
        document_ids: Optional[list[str]] = None,
        top_k: int = 4,
    ) -> list[dict]:
        """
        Perform cosine similarity search for a query.
        """
        if not self._records or not query:
            return []
            
        query_vectors = await get_embeddings([query])
        if not query_vectors:
            return []
        query_vector = query_vectors[0]
        
        candidates = self._records
        if document_ids:
            doc_set = set(document_ids)
            candidates = [r for r in candidates if r["doc_id"] in doc_set]
            
        if not candidates:
            return []
            
        scored = []
        for record in candidates:
            score = _cosine_similarity(query_vector, record["vector"])
            scored.append({
                "chunk_id": record["id"],
                "doc_id": record["doc_id"],
                "text": record["text"],
                "score": round(score, 4),
                "metadata": record["metadata"],
            })
            
        # Sort descending by similarity score
        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:top_k]
        
    def delete_document(self, document_id: str) -> int:
        """Delete all indexed chunks for a document."""
        initial_len = len(self._records)
        self._records = [r for r in self._records if r["doc_id"] != document_id]
        deleted_count = initial_len - len(self._records)
        logger.info(f"Deleted {deleted_count} chunks for document {document_id}")
        return deleted_count


def _cosine_similarity(v1: list[float], v2: list[float]) -> float:
    """Calculate cosine similarity between two unit or arbitrary vectors."""
    dot = sum(a * b for a, b in zip(v1, v2))
    norm_a = math.sqrt(sum(a * a for a in v1))
    norm_b = math.sqrt(sum(b * b for b in v2))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


# Global singleton instance
_vector_store = VectorStore()


def get_vector_store() -> VectorStore:
    """Retrieve the global vector store instance."""
    return _vector_store
