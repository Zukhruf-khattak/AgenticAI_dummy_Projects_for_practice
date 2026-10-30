import os
from pathlib import Path
from typing import List, Optional
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.config import KNOWLEDGE_BASE_DIR


def load_knowledge_base_documents(
    directory_path: Optional[str] = None,
) -> List[Document]:
    """Load all markdown and text documents from the knowledge base directory.

    Args:
        directory_path: Path to knowledge base directory. Defaults to KNOWLEDGE_BASE_DIR.

    Returns:
        List of LangChain Document objects with source filename metadata.
    """
    kb_path = Path(directory_path) if directory_path else Path(KNOWLEDGE_BASE_DIR)
    documents: List[Document] = []

    if not kb_path.exists() or not kb_path.is_dir():
        return documents

    for root, _, files in os.walk(kb_path):
        for file in sorted(files):
            if file.endswith((".md", ".txt")):
                file_full_path = os.path.join(root, file)
                try:
                    with open(file_full_path, "r", encoding="utf-8") as f:
                        content = f.read().strip()
                        if content:
                            doc = Document(
                                page_content=content,
                                metadata={
                                    "source": file,
                                    "file_path": file_full_path,
                                },
                            )
                            documents.append(doc)
                except Exception as exc:
                    print(f"Warning: Failed to load document {file_full_path}: {exc}")

    return documents


def split_documents(
    documents: List[Document],
    chunk_size: int = 800,
    chunk_overlap: int = 100,
) -> List[Document]:
    """Split LangChain documents into smaller, overlapping chunks suitable for retrieval.

    Args:
        documents: List of full documents to split.
        chunk_size: Maximum characters per chunk. Default is 800.
        chunk_overlap: Character overlap between contiguous chunks. Default is 100.

    Returns:
        List of chunked Document objects preserving original metadata.
    """
    if not documents:
        return []

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n## ", "\n### ", "\n\n", "\n", " ", ""],
    )
    return splitter.split_documents(documents)
