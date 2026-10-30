from typing import Any, List, Optional
from langchain_core.documents import Document

from backend.rag.vectorstore import get_or_create_vectorstore


def get_knowledge_retriever(
    k: int = 4,
    persist_directory: Optional[str] = None,
    embedding_function: Optional[Any] = None,
):
    """Create and return a LangChain retriever configured for similarity search.

    Args:
        k: Number of most relevant document chunks to retrieve (default is 4).
        persist_directory: Custom Chroma directory path.
        embedding_function: Custom embedding function.

    Returns:
        VectorStoreRetriever instance.
    """
    vectorstore = get_or_create_vectorstore(
        persist_directory=persist_directory,
        embedding_function=embedding_function,
    )
    return vectorstore.as_retriever(search_kwargs={"k": k})


def retrieve_knowledge(
    query: str,
    k: int = 4,
    persist_directory: Optional[str] = None,
    embedding_function: Optional[Any] = None,
) -> List[Document]:
    """Retrieve top-k relevant knowledge base document chunks for a query.

    Args:
        query: User's question or search phrase.
        k: Number of chunks to retrieve (default is 4).
        persist_directory: Custom Chroma directory path.
        embedding_function: Custom embedding function.

    Returns:
        List of matching Document objects containing page_content and metadata.
    """
    if not query or not query.strip():
        return []

    vectorstore = get_or_create_vectorstore(
        persist_directory=persist_directory,
        embedding_function=embedding_function,
    )
    return vectorstore.similarity_search(query, k=k)
