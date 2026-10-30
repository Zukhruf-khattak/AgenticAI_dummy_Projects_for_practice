import sys
from typing import Optional
from backend.config import KNOWLEDGE_BASE_DIR, CHROMA_PERSIST_DIRECTORY
from backend.rag.loader import load_knowledge_base_documents, split_documents
from backend.rag.vectorstore import add_documents_to_vectorstore


def build_knowledge_index(
    kb_dir: Optional[str] = None,
    persist_dir: Optional[str] = None,
    chunk_size: int = 800,
    chunk_overlap: int = 100,
) -> int:
    """Build or rebuild the Chroma vector index from knowledge base markdown files.

    Args:
        kb_dir: Path to directory containing knowledge base documents.
        persist_dir: Path to Chroma persistence directory.
        chunk_size: Text splitter chunk size.
        chunk_overlap: Text splitter chunk overlap.

    Returns:
        Total number of document chunks indexed.
    """
    target_kb = kb_dir or KNOWLEDGE_BASE_DIR
    target_persist = persist_dir or CHROMA_PERSIST_DIRECTORY

    print("==================================================")
    print("Building KPK Property Assistant RAG Vector Index")
    print("==================================================")
    print(f"Knowledge Base Source: {target_kb}")
    print(f"Vector Store Target:   {target_persist}")

    # 1. Load documents
    raw_docs = load_knowledge_base_documents(target_kb)
    if not raw_docs:
        print("Warning: No markdown or text documents found in knowledge base directory.")
        return 0

    print(f"[OK] Loaded {len(raw_docs)} document(s):")
    for doc in raw_docs:
        source = doc.metadata.get("source", "Unknown")
        print(f"  - {source} ({len(doc.page_content)} characters)")

    # 2. Split documents into chunks
    chunks = split_documents(
        raw_docs,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    print(f"\n[OK] Generated {len(chunks)} text chunk(s) (chunk_size={chunk_size}, overlap={chunk_overlap})")

    # 3. Embed and store in Chroma
    print("\nGenerating embeddings and saving to Chroma vector store...")
    add_documents_to_vectorstore(
        documents=chunks,
        persist_directory=target_persist,
    )
    print(f"[OK] Successfully indexed and persisted {len(chunks)} chunks to {target_persist}")
    print("==================================================")
    return len(chunks)


if __name__ == "__main__":
    try:
        total = build_knowledge_index()
        sys.exit(0 if total > 0 else 1)
    except Exception as e:
        print(f"Error building vector index: {e}", file=sys.stderr)
        sys.exit(1)
