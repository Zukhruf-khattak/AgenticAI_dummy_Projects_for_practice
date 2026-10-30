import os
from typing import Any, List, Optional
from langchain_core.documents import Document
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from backend.config import (
    GOOGLE_API_KEY,
    EMBEDDING_MODEL,
    CHROMA_PERSIST_DIRECTORY,
)


def get_embedding_function(api_key: Optional[str] = None) -> Any:
    """Initialize and return the configured Google Gemini Embeddings model.

    Args:
        api_key: Optional Google API key. Defaults to GOOGLE_API_KEY from config.

    Returns:
        GoogleGenerativeAIEmbeddings instance.
    """
    key = api_key or GOOGLE_API_KEY
    if not key:
        raise ValueError(
            "GOOGLE_API_KEY or GEMINI_API_KEY must be set in environment variables for embeddings."
        )

    return GoogleGenerativeAIEmbeddings(
        model=EMBEDDING_MODEL,
        google_api_key=key,
    )


def get_or_create_vectorstore(
    persist_directory: Optional[str] = None,
    embedding_function: Optional[Any] = None,
    collection_name: str = "kpk_property_knowledge",
) -> Chroma:
    """Load or initialize a persistent Chroma vector store.

    Args:
        persist_directory: Path to Chroma storage directory. Defaults to CHROMA_PERSIST_DIRECTORY.
        embedding_function: LangChain compatible embedding instance.
        collection_name: Name of the Chroma collection.

    Returns:
        Chroma vector store instance.
    """
    target_dir = persist_directory or CHROMA_PERSIST_DIRECTORY
    os.makedirs(target_dir, exist_ok=True)

    embedder = embedding_function or get_embedding_function()

    return Chroma(
        collection_name=collection_name,
        embedding_function=embedder,
        persist_directory=target_dir,
    )


def add_documents_to_vectorstore(
    documents: List[Document],
    vectorstore: Optional[Chroma] = None,
    persist_directory: Optional[str] = None,
    embedding_function: Optional[Any] = None,
    collection_name: str = "kpk_property_knowledge",
) -> Chroma:
    """Add document chunks to the Chroma vector store and persist them to disk.

    Args:
        documents: List of chunked Document objects to index.
        vectorstore: Existing Chroma vectorstore. If None, one will be created.
        persist_directory: Target storage directory.
        embedding_function: Embedding provider instance.
        collection_name: Target collection name.

    Returns:
        Updated Chroma vector store instance.
    """
    store = vectorstore or get_or_create_vectorstore(
        persist_directory=persist_directory,
        embedding_function=embedding_function,
        collection_name=collection_name,
    )

    if documents:
        store.add_documents(documents)

    return store
