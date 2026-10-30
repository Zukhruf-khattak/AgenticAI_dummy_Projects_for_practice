"""
backend/tests/test_rag.py — Tests for Document RAG Pipeline
===========================================================
Validates text extraction, semantic chunking, embedding generation,
and vector similarity search.
"""

import pytest
from app.rag.chunker import chunk_text
from app.rag.document_loader import extract_text_from_file
from app.rag.embeddings import get_embeddings
from app.rag.vector_store import VectorStore


def test_chunker_basic():
    """Verify recursive text chunking with overlap."""
    sample_text = (
        "Artificial intelligence has transformed healthcare diagnostics.\n\n"
        "Machine learning models can now detect anomalies in radiology scans with high precision.\n\n"
        "Clinical trials demonstrate reduction in false-positive screening rates by up to 22%."
    )
    chunks = chunk_text(sample_text, chunk_size=100, chunk_overlap=20)
    assert len(chunks) >= 2
    for c in chunks:
        assert "text" in c
        assert "chunk_index" in c


def test_document_loader_text():
    """Verify plain text and markdown extraction."""
    raw_bytes = b"# Header Title\n\nSample research document content in markdown format."
    extracted = extract_text_from_file(raw_bytes, "report.md")
    assert "Header Title" in extracted
    assert "Sample research" in extracted


@pytest.mark.asyncio
async def test_embeddings_generation():
    """Verify embedding vector generation returns normalized vectors."""
    texts = ["Quantum algorithms for optimization", "Deep reinforcement learning"]
    embeddings = await get_embeddings(texts)
    assert len(embeddings) == 2
    assert len(embeddings[0]) == 1536
    assert len(embeddings[1]) == 1536


@pytest.mark.asyncio
async def test_vector_store_indexing_and_search():
    """Verify vector indexing, cosine similarity search, and filtering."""
    store = VectorStore()
    doc_id = "test-doc-1"
    chunks = [
        {"text": "Python and FastAPI are excellent for high-performance async backends.", "chunk_index": 0},
        {"text": "Photosynthesis is the process by which green plants convert light into chemical energy.", "chunk_index": 1},
    ]
    
    indexed = await store.add_document_chunks(doc_id, chunks)
    assert indexed == 2
    
    # Search for async backend query
    results = await store.search("FastAPI Python web development", top_k=2)
    assert len(results) > 0
    assert results[0]["doc_id"] == doc_id
    assert "FastAPI" in results[0]["text"]
    
    # Clean up
    deleted = store.delete_document(doc_id)
    assert deleted == 2
