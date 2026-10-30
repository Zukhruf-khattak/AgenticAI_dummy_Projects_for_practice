"""
app/rag/embeddings.py — Vector Embeddings Generator
===================================================
Generates dense vector embeddings using OpenAI-compatible API
with offline fallback for tests and development.
"""

import hashlib
import logging
import math
from typing import Sequence
from app.core.config import settings

logger = logging.getLogger(__name__)


async def get_embeddings(texts: Sequence[str]) -> list[list[float]]:
    """
    Generate vector embeddings for a list of text strings.
    
    Returns:
        list[list[float]]: 1536-dimensional embedding vectors.
    """
    if not texts:
        return []
        
    # Check if OpenAI API key is configured
    if (
        settings.LLM_API_KEY
        and settings.LLM_API_KEY != "your-api-key-here"
        and not settings.LLM_API_KEY.startswith("your-")
    ):
        try:
            from openai import AsyncOpenAI
            client = AsyncOpenAI(
                api_key=settings.LLM_API_KEY,
                base_url=settings.LLM_BASE_URL,
            )
            response = await client.embeddings.create(
                model=settings.EMBEDDING_MODEL,
                input=list(texts),
            )
            return [data.embedding for data in response.data]
        except Exception as e:
            logger.warning(f"Live embedding generation failed: {e}. Using deterministic fallback.")
            
    # Deterministic pseudo-embedding for testing / offline usage
    return [_generate_mock_embedding(text, settings.EMBEDDING_DIMENSION) for text in texts]


def _generate_mock_embedding(text: str, dimension: int = 1536) -> list[float]:
    """Generate a unit-normalized deterministic vector from text hash."""
    seed = hashlib.sha256(text.encode("utf-8")).digest()
    raw_vector = []
    for i in range(dimension):
        byte_val = seed[i % len(seed)]
        # Map byte to [-1, 1] range
        val = math.sin((i + 1) * byte_val)
        raw_vector.append(val)
        
    # L2 normalize vector
    norm = math.sqrt(sum(x * x for x in raw_vector))
    if norm > 0:
        return [x / norm for x in raw_vector]
    return raw_vector
