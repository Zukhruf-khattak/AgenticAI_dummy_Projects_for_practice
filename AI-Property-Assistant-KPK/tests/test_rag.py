import os
import shutil
import tempfile
import pytest
from unittest.mock import patch, MagicMock
from langchain_core.documents import Document
from langchain_core.messages import AIMessage
from langchain_core.embeddings import FakeEmbeddings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

import backend.mcp.property_server as mcp_server
from backend.database.connection import Base
from backend.database.seed import seed_properties
from backend.rag.loader import (
    load_knowledge_base_documents,
    split_documents,
)
from backend.rag.vectorstore import (
    get_or_create_vectorstore,
    add_documents_to_vectorstore,
)
from backend.rag.retriever import retrieve_knowledge
from backend.agents.document_agent import (
    run_document_agent,
    format_context_with_sources,
)
from backend.workflows.state import PropertyWorkflowState
from backend.workflows.nodes import coordinator, document_rag, parse_request
from backend.workflows.graph import run_property_workflow, route_intent
from backend.main import app

# Shared in-memory SQLite database for reliable test isolation
TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture(scope="module", autouse=True)
def setup_rag_test_db():
    """Setup in-memory SQLite database and seed properties for RAG testing."""
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    seed_session = TestingSessionLocal()
    seed_properties(session=seed_session)
    seed_session.close()

    original_session_local = mcp_server.SessionLocal
    mcp_server.SessionLocal = TestingSessionLocal

    yield TestingSessionLocal

    mcp_server.SessionLocal = original_session_local
    Base.metadata.drop_all(bind=engine)



@pytest.fixture
def temp_chroma_dir():
    """Create a clean temporary directory for isolated Chroma vectorstore tests."""
    temp_dir = tempfile.mkdtemp(prefix="test_chroma_")
    yield temp_dir
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
def fake_embeddings():
    """Return deterministic fake embeddings for unit testing without API calls."""
    return FakeEmbeddings(size=384)


# =====================================================================
# 1. Document Loading & Text Chunking Tests
# =====================================================================


def test_load_knowledge_base_documents():
    """Test 1: Loader finds and parses all markdown files in knowledge base."""
    docs = load_knowledge_base_documents()
    assert len(docs) >= 5
    sources = [doc.metadata.get("source") for doc in docs]
    assert "property_buying_guide.md" in sources
    assert "property_verification.md" in sources
    assert "property_documents.md" in sources
    assert "property_types.md" in sources
    assert "kpk_property_guidelines.md" in sources

    for doc in docs:
        assert len(doc.page_content.strip()) > 0
        assert "source" in doc.metadata


def test_load_missing_directory():
    """Test 2: Loader handles non-existent directories gracefully."""
    docs = load_knowledge_base_documents(directory_path="/path/to/nonexistent/kb")
    assert docs == []


def test_split_documents_chunks():
    """Test 3: Documents are split into overlapping chunks preserving metadata."""
    sample_docs = [
        Document(
            page_content=(
                "# Verification Guide\n\n"
                "## Section 1: Title Verification\n"
                "Always check Fard-e-Malkiat and Registry before buying property.\n\n"
                "## Section 2: Mutation (Inteqal)\n"
                "Mutation updates the government revenue record (Register Haqdaran).\n\n"
                "## Section 3: NOC from Authorities\n"
                "Ensure PDA or TMA has approved the layout plan."
            ),
            metadata={"source": "test_verification.md"},
        )
    ]
    chunks = split_documents(sample_docs, chunk_size=120, chunk_overlap=20)
    assert len(chunks) >= 2
    for chunk in chunks:
        assert chunk.metadata.get("source") == "test_verification.md"
        assert len(chunk.page_content) > 0


# =====================================================================
# 2. Vector Store & Retrieval Tests
# =====================================================================


def test_vectorstore_creation_and_persistence(temp_chroma_dir, fake_embeddings):
    """Test 4: Chroma vectorstore can be created, indexed, and queried."""
    sample_chunks = [
        Document(
            page_content="Fard-e-Malkiat is the primary ownership title document in KPK.",
            metadata={"source": "property_documents.md"},
        ),
        Document(
            page_content="In KPK, 1 Marla is equivalent to 225 square feet in urban areas.",
            metadata={"source": "property_types.md"},
        ),
        Document(
            page_content="Peshawar Development Authority (PDA) regulates Hayatabad and Regi Model Town.",
            metadata={"source": "kpk_property_guidelines.md"},
        ),
    ]

    vectorstore = add_documents_to_vectorstore(
        documents=sample_chunks,
        persist_directory=temp_chroma_dir,
        embedding_function=fake_embeddings,
    )
    assert vectorstore is not None

    # Verify retrieval
    results = retrieve_knowledge(
        query="What is Fard-e-Malkiat?",
        k=3,
        persist_directory=temp_chroma_dir,
        embedding_function=fake_embeddings,
    )
    assert len(results) > 0
    assert any("Fard-e-Malkiat" in r.page_content for r in results)


def test_retriever_empty_query(temp_chroma_dir, fake_embeddings):
    """Test 5: Empty queries return an empty list without crashing."""
    results = retrieve_knowledge(
        query="",
        k=4,
        persist_directory=temp_chroma_dir,
        embedding_function=fake_embeddings,
    )
    assert results == []


# =====================================================================
# 3. Document Agent Tests
# =====================================================================


def test_document_agent_empty_query_rejected():
    """Test 6: Empty queries raise ValueError in Document Agent."""
    with pytest.raises(ValueError, match="cannot be empty"):
        run_document_agent("")
    with pytest.raises(ValueError, match="cannot be empty"):
        run_document_agent("   ")


def test_document_agent_grounded_response():
    """Test 7: Document Agent synthesizes grounded answer with source citation."""
    mock_retriever = MagicMock()
    mock_retriever.invoke.return_value = [
        Document(
            page_content="Fard-e-Malkiat and Mutation (Inteqal) are essential title documents.",
            metadata={"source": "property_documents.md"},
        ),
        Document(
            page_content="Always verify ownership with the local Arazi Record Center.",
            metadata={"source": "property_verification.md"},
        ),
    ]

    mock_llm = MagicMock()
    mock_llm.invoke.return_value = AIMessage(
        content="Before buying property, you should verify the Fard-e-Malkiat and Mutation (Inteqal)."
    )

    response = run_document_agent(
        user_query="What documents are needed before buying property?",
        retriever=mock_retriever,
        llm_instance=mock_llm,
    )

    assert "Fard-e-Malkiat" in response
    assert "property_documents.md" in response or "property_verification.md" in response
    assert mock_llm.invoke.called


def test_document_agent_insufficient_context():
    """Test 8: Document Agent handles empty retrieval context cleanly."""
    mock_retriever = MagicMock()
    mock_retriever.invoke.return_value = []

    response = run_document_agent(
        user_query="Can I build a nuclear reactor in Hayatabad?",
        retriever=mock_retriever,
    )

    assert "don't have enough information in the current knowledge base" in response.lower()


# =====================================================================
# 4. LangGraph Workflow Routing & Node Tests
# =====================================================================


def test_coordinator_routes_knowledge_vs_property():
    """Test 9: Coordinator correctly classifies RAG knowledge vs Property search."""
    # Knowledge / RAG Query
    state_rag: PropertyWorkflowState = {
        "user_query": "What documents are normally required when buying property?"
    }
    parsed_rag = parse_request(state_rag)
    state_rag.update(parsed_rag)
    coord_rag = coordinator(state_rag)
    assert coord_rag["intent"] == "document_rag"
    assert coord_rag["selected_agent"] == "document_rag"
    assert route_intent(coord_rag) == "document_rag"

    # Property Search Query
    state_search: PropertyWorkflowState = {
        "user_query": "Find a 10 marla house in Peshawar under 3 crore"
    }
    parsed_search = parse_request(state_search)
    state_search.update(parsed_search)
    coord_search = coordinator(state_search)
    assert coord_search["intent"] == "property_search"
    assert coord_search["selected_agent"] == "property_search"
    assert route_intent(coord_search) == "property_search"

    # Unsupported Query
    state_unsupp: PropertyWorkflowState = {
        "user_query": "Who is the prime minister of Japan?"
    }
    parsed_unsupp = parse_request(state_unsupp)
    state_unsupp.update(parsed_unsupp)
    coord_unsupp = coordinator(state_unsupp)
    assert coord_unsupp["intent"] == "unsupported"
    assert coord_unsupp["selected_agent"] == "none"
    assert route_intent(coord_unsupp) == "unsupported_request"


def test_workflow_e2e_document_rag_flow():
    """Test 10: End-to-end execution of knowledge query through LangGraph document_rag route."""
    with patch("backend.workflows.nodes.run_document_agent") as mock_doc_agent:
        mock_doc_agent.return_value = (
            "Required documents include Sale Deed, Fard-e-Malkiat, and Mutation.\n\n"
            "**Source:** `property_documents.md`"
        )

        response = run_property_workflow("What documents are required when buying property?")
        assert mock_doc_agent.called
        assert "Sale Deed" in response
        assert "property_documents.md" in response


def test_chat_api_rag_endpoint():
    """Test 11: POST /api/chat processes RAG knowledge questions correctly."""
    client = TestClient(app)

    with patch("backend.workflows.nodes.run_document_agent") as mock_doc_agent:
        mock_doc_agent.return_value = (
            "You should check title deed, authority NOC, and utility dues.\n\n"
            "**Source:** `property_verification.md`"
        )
        res = client.post(
            "/api/chat",
            json={"message": "What should I verify before buying a house?"},
        )
        assert res.status_code == 200
        data = res.json()
        assert "property_verification.md" in data["response"]
