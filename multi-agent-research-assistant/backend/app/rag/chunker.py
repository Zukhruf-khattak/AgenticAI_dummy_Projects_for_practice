"""
app/rag/chunker.py — Semantic & Recursive Text Chunker
======================================================
Splits extracted document text into manageable chunks with overlap for RAG.
"""

from typing import Optional


def chunk_text(
    text: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 150,
    metadata: Optional[dict] = None,
) -> list[dict]:
    """
    Split text recursively on natural boundaries: paragraphs, newlines, sentences, spaces.
    
    Returns:
        list[dict]: List of chunk dicts containing 'text', 'chunk_index', and 'metadata'.
    """
    if not text or not text.strip():
        return []
        
    separators = ["\n\n", "\n", ". ", "? ", "! ", " ", ""]
    chunks_text = _split_recursive(text.strip(), separators, chunk_size, chunk_overlap)
    
    result = []
    for idx, c in enumerate(chunks_text):
        c_clean = c.strip()
        if c_clean:
            chunk_dict = {
                "text": c_clean,
                "chunk_index": idx,
                "metadata": metadata.copy() if metadata else {},
            }
            result.append(chunk_dict)
            
    return result


def _split_recursive(
    text: str,
    separators: list[str],
    chunk_size: int,
    chunk_overlap: int,
) -> list[str]:
    """Helper implementing recursive hierarchical text splitting."""
    if len(text) <= chunk_size or not separators:
        return [text] if text else []
        
    sep = separators[0]
    next_seps = separators[1:]
    
    if sep == "":
        # Character-level split
        chunks = []
        start = 0
        while start < len(text):
            end = min(start + chunk_size, len(text))
            chunks.append(text[start:end])
            start += max(1, chunk_size - chunk_overlap)
        return chunks
        
    splits = text.split(sep)
    accumulated_chunks = []
    current_chunk = []
    current_len = 0
    
    for split in splits:
        if not split:
            continue
            
        split_len = len(split) + len(sep)
        if current_len + split_len > chunk_size and current_chunk:
            combined = sep.join(current_chunk)
            accumulated_chunks.append(combined)
            
            # Keep overlap elements
            overlap_chunk = []
            overlap_len = 0
            for item in reversed(current_chunk):
                if overlap_len + len(item) + len(sep) <= chunk_overlap:
                    overlap_chunk.insert(0, item)
                    overlap_len += len(item) + len(sep)
                else:
                    break
            current_chunk = overlap_chunk
            current_len = overlap_len
            
        if split_len > chunk_size and next_seps:
            # Sub-split this oversized piece
            sub_chunks = _split_recursive(split, next_seps, chunk_size, chunk_overlap)
            accumulated_chunks.extend(sub_chunks)
        else:
            current_chunk.append(split)
            current_len += split_len
            
    if current_chunk:
        accumulated_chunks.append(sep.join(current_chunk))
        
    return accumulated_chunks
