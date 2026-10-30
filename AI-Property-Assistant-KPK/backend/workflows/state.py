from typing import List, Optional, TypedDict


class PropertyWorkflowState(TypedDict, total=False):
    """Shared state for the KPK Property Assistant LangGraph workflow.

    Attributes:
        user_query: Raw natural-language query entered by the user.
        intent: Detected user intent ('property_search', 'document_rag', 'unsupported').
        location: Extracted KPK city or locality (e.g. 'Peshawar', 'Hayatabad').
        property_type: Extracted property type (e.g. 'House', 'Flat', 'Plot', 'Commercial').
        purpose: Extracted purpose ('For Sale', 'For Rent').
        budget: Maximum budget in PKR extracted from query (e.g. 30000000).
        size_marla: Property size in Marla extracted from query (e.g. 10.0).
        requirements: Additional specific constraints (e.g. ['3 bedrooms', 'gas', 'parking']).
        selected_agent: The agent or destination selected by coordinator ('property_search', 'document_rag', 'none').
        tool_results: Raw or formatted output returned by Property Search Agent or Document Agent.
        retrieved_documents: Compact representation or sources of documents retrieved for RAG.
        final_response: Final synthesized answer presented to the user.
        error: Error message or notice if validation fails or an agent encounters an issue.
    """

    user_query: str
    intent: str
    property_id: Optional[str]
    location: Optional[str]
    property_type: Optional[str]
    purpose: Optional[str]
    budget: Optional[float]
    size_marla: Optional[float]
    requirements: List[str]
    selected_agent: str
    tool_results: Optional[str]
    retrieved_documents: Optional[List[str]]
    final_response: str
    error: Optional[str]
