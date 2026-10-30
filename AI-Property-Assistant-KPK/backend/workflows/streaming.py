import json
import re
from typing import Any, AsyncGenerator, Dict, List, Optional
from langchain_core.documents import Document
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from backend.config import GOOGLE_API_KEY, GEMINI_MODEL
from backend.rag.retriever import retrieve_knowledge
from backend.agents.document_agent import (
    DOCUMENT_SYSTEM_PROMPT,
    format_context_with_sources,
    get_clean_source_title,
    _extract_text,
    _generate_fallback_summary,
)
from backend.agents.property_agent import SYSTEM_PROMPT as PROPERTY_SYSTEM_PROMPT
import backend.mcp.property_server as property_mcp
from backend.workflows.nodes import (
    parse_request,
    coordinator,
    unsupported_request,
)
from backend.workflows.state import PropertyWorkflowState


def _format_sse_event(data: Dict[str, Any]) -> str:
    """Format a Python dictionary as a Server-Sent Event (SSE) line."""
    return f"data: {json.dumps(data)}\n\n"


async def stream_property_workflow(user_query: str) -> AsyncGenerator[str, None]:
    """Execute the KPK Property Assistant workflow with real-time token streaming.

    Yields:
        SSE-formatted string events:
        - {"type": "status", "status": "..."}
        - {"type": "chunk", "text": "..."}
        - {"type": "done", "response": "...", "sources": [...], "properties": [...]}
        - {"type": "error", "message": "..."}
    """
    clean_query = user_query.strip() if user_query else ""
    if not clean_query:
        yield _format_sse_event({"type": "error", "message": "User query cannot be empty."})
        return

    # Initial workflow state
    state: PropertyWorkflowState = {
        "user_query": clean_query,
        "intent": "",
        "location": None,
        "property_type": None,
        "purpose": None,
        "budget": None,
        "size_marla": None,
        "requirements": [],
        "selected_agent": "",
        "tool_results": None,
        "retrieved_documents": None,
        "final_response": "",
        "error": None,
    }

    try:
        # Step 1: Parsing & Intent Determination
        yield _format_sse_event({"type": "status", "status": "Understanding your request..."})
        
        parsed = parse_request(state)
        state.update(parsed)
        
        coord = coordinator(state)
        intent = coord.get("intent", "unsupported")
        state["intent"] = intent

        # =====================================================================
        # ROUTE 1: DOCUMENT RAG STREAMING
        # =====================================================================
        if intent == "document_rag":
            yield _format_sse_event({"type": "status", "status": "Searching the knowledge base..."})
            
            try:
                retrieved_docs: List[Document] = retrieve_knowledge(clean_query, k=4)
            except Exception:
                retrieved_docs = []

            if not retrieved_docs:
                fallback_msg = (
                    "I don't have enough information in the current knowledge base to answer this reliably. "
                    "Please consult authorized property or municipal advisors for detailed guidance."
                )
                yield _format_sse_event({"type": "chunk", "text": fallback_msg})
                yield _format_sse_event({"type": "done", "response": fallback_msg, "sources": []})
                return

            unique_sources = sorted(
                list(
                    {
                        doc.metadata.get("source", "property_buying_guide.md")
                        for doc in retrieved_docs
                        if doc.metadata.get("source")
                    }
                )
            )
            sources_list = [
                {"title": get_clean_source_title(s), "source": s} for s in unique_sources
            ]

            yield _format_sse_event({"type": "status", "status": "Preparing an answer..."})

            # Check for API key
            if not GOOGLE_API_KEY:
                fallback_ans = _generate_fallback_summary(clean_query, retrieved_docs)
                yield _format_sse_event({"type": "chunk", "text": fallback_ans})
                yield _format_sse_event({"type": "done", "response": fallback_ans, "sources": sources_list})
                return

            context_text = format_context_with_sources(retrieved_docs)
            user_prompt = f"""RETRIEVED KNOWLEDGE CONTEXT:
{context_text}

USER QUESTION:
{clean_query}

Provide a clean, concise, structured response using the retrieved knowledge context above.
Do not dump raw chunks or markdown headers from the sources.
Use structured bullet points or numbered sections.
At the end, include a brief educational disclaimer:
'Important: This information is provided for educational and practice purposes and is not official legal advice.'"""

            messages = [
                SystemMessage(content=DOCUMENT_SYSTEM_PROMPT),
                HumanMessage(content=user_prompt),
            ]

            llm = ChatGoogleGenerativeAI(
                model=GEMINI_MODEL,
                google_api_key=GOOGLE_API_KEY,
                temperature=0.0,
                max_retries=1,
            )

            full_response_parts: List[str] = []
            try:
                async for chunk in llm.astream(messages):
                    text = _extract_text(chunk.content)
                    if text:
                        full_response_parts.append(text)
                        yield _format_sse_event({"type": "chunk", "text": text})
            except Exception:
                # LLM rate limit or network exception -> synthesize clean fallback
                fallback_ans = _generate_fallback_summary(clean_query, retrieved_docs)
                # If nothing was streamed yet, stream the clean fallback
                if not full_response_parts:
                    yield _format_sse_event({"type": "chunk", "text": fallback_ans})
                    yield _format_sse_event({"type": "done", "response": fallback_ans, "sources": sources_list})
                    return
                else:
                    full_response = "".join(full_response_parts)
                    yield _format_sse_event({"type": "done", "response": full_response, "sources": sources_list})
                    return

            full_response = "".join(full_response_parts).strip()

            # Append Sources section if not already in response
            if unique_sources and "**Sources**" not in full_response and "Sources:" not in full_response:
                sources_lines = [f"• {get_clean_source_title(s)} ({s})" for s in unique_sources]
                sources_section = "\n\n**Sources**\n" + "\n".join(sources_lines)
                yield _format_sse_event({"type": "chunk", "text": sources_section})
                full_response = f"{full_response}{sources_section}"

            yield _format_sse_event({
                "type": "done",
                "response": full_response,
                "sources": sources_list,
            })
            return

        # =====================================================================
        # ROUTE 2: PROPERTY SEARCH STREAMING
        # =====================================================================
        elif intent == "property_search":
            yield _format_sse_event({"type": "status", "status": "Searching properties..."})

            # Check if query is looking for a specific property ID (e.g. KPK-PROP-00003)
            prop_id_match = re.search(r"\b(KPK-PROP-\d{5})\b", clean_query, re.IGNORECASE)
            if prop_id_match:
                target_id = prop_id_match.group(1).upper()
                yield _format_sse_event({"type": "status", "status": "Retrieving property details..."})
                
                try:
                    prop_data = property_mcp.get_property(target_id)
                except Exception:
                    prop_data = None

                if prop_data and not prop_data.get("error"):
                    p = prop_data
                    price = p.get("price_pkr", 0)
                    price_fmt = (
                        f"PKR {price / 10_000_000:.2f} Crore"
                        if price >= 10_000_000
                        else (f"PKR {price / 100_000:.2f} Lakh" if price >= 100_000 else f"PKR {price:,}")
                    )
                    parking_str = "Available" if p.get("parking_available") else "Not specified"
                    
                    prop_text = (
                        f"Here are the details for **{target_id}** from our verified KPK database:\n\n"
                        f"### {p.get('size_marla')} Marla {p.get('property_type', 'Property')} in {p.get('locality', '')}, {p.get('city')}\n"
                        f"* **Property ID:** [{target_id}]\n"
                        f"* **Purpose:** {p.get('purpose', 'For Sale')}\n"
                        f"* **Price:** {price_fmt}\n"
                        f"* **Bedrooms / Bathrooms:** {p.get('bedrooms', 'N/A')} Bed / {p.get('bathrooms', 'N/A')} Bath\n"
                        f"* **Parking:** {parking_str}\n"
                        f"* **Location:** {p.get('locality', '')}, {p.get('city')}, Khyber Pakhtunkhwa\n"
                        f"* **Description:** {p.get('description', 'Verified property listing in prime KPK location.')}\n"
                    )
                    yield _format_sse_event({"type": "chunk", "text": prop_text})
                    yield _format_sse_event({"type": "done", "response": prop_text, "properties": [p]})
                    return
                else:
                    not_found_text = f"I could not find property **{target_id}** in the KPK property database. Please verify the Property ID and try again."
                    yield _format_sse_event({"type": "chunk", "text": not_found_text})
                    yield _format_sse_event({"type": "done", "response": not_found_text})
                    return

            # General Property Search Filters
            city = state.get("location")
            p_type = state.get("property_type")
            budget = state.get("budget")
            size = state.get("size_marla")
            reqs = state.get("requirements", [])

            yield _format_sse_event({"type": "status", "status": "Checking matching listings..."})

            parking_needed = "parking" in reqs
            bedrooms_filter = None
            for r in reqs:
                bm = re.search(r"(\d+)\s*bedrooms?", r)
                if bm:
                    bedrooms_filter = int(bm.group(1))

            try:
                db_results = property_mcp.search_properties(
                    city=city,
                    property_type=p_type,
                    max_price=int(budget) if budget else None,
                    max_size=int(size) if size else None,
                    bedrooms=bedrooms_filter,
                    parking_available=True if parking_needed else None,
                    limit=5,
                )
            except Exception:
                db_results = []

            # If no direct match with strict filters, try relaxed search without bedrooms/parking
            if not db_results and (bedrooms_filter or parking_needed):
                try:
                    db_results = property_mcp.search_properties(
                        city=city,
                        property_type=p_type,
                        max_price=int(budget) if budget else None,
                        max_size=int(size) if size else None,
                        limit=5,
                    )
                except Exception:
                    db_results = []

            if db_results and isinstance(db_results, list):
                yield _format_sse_event({"type": "status", "status": "Preparing results..."})

                # Format factual property lines for prompt / stream
                lines = []
                for p in db_results:
                    price = p.get("price_pkr", 0)
                    if price >= 10_000_000:
                        price_fmt = f"PKR {price / 10_000_000:.2f} Crore"
                    elif price >= 100_000:
                        price_fmt = f"PKR {price / 100_000:.2f} Lakh"
                    else:
                        price_fmt = f"PKR {price:,}"

                    parking_str = "Available" if p.get("parking_available") else "No"
                    lines.append(
                        f"• [{p.get('property_id')}] {p.get('size_marla', '')} Marla {p.get('property_type', 'Property')} in {p.get('locality', '')}, {p.get('city')}\n"
                        f"  Price: {price_fmt} | Beds: {p.get('bedrooms', 'N/A')} | Baths: {p.get('bathrooms', 'N/A')} | Parking: {parking_str}\n"
                        f"  Description: {p.get('description', '')}"
                    )

                properties_context = "\n\n".join(lines)

                # Attempt LLM streaming synthesis
                if GOOGLE_API_KEY:
                    synthesis_prompt = f"""FACTUAL MATCHING KPK PROPERTIES:
{properties_context}

USER QUERY:
{clean_query}

Summarize these matching properties clearly and conversationally.
For each property, include the Property ID like [{db_results[0].get('property_id')}], Location, Type, Size, and Price in PKR/Crore/Lakh.
Do not invent listings not listed above."""

                    messages = [
                        SystemMessage(content=PROPERTY_SYSTEM_PROMPT),
                        HumanMessage(content=synthesis_prompt),
                    ]

                    llm = ChatGoogleGenerativeAI(
                        model=GEMINI_MODEL,
                        google_api_key=GOOGLE_API_KEY,
                        temperature=0.0,
                        max_retries=1,
                    )

                    full_response_parts = []
                    try:
                        async for chunk in llm.astream(messages):
                            text = _extract_text(chunk.content)
                            if text:
                                full_response_parts.append(text)
                                yield _format_sse_event({"type": "chunk", "text": text})
                    except Exception:
                        pass

                    if full_response_parts:
                        full_response = "".join(full_response_parts).strip()
                        yield _format_sse_event({
                            "type": "done",
                            "response": full_response,
                            "properties": db_results,
                        })
                        return

                # Fallback structured stream
                fallback_heading = f"I found {len(db_results)} matching properties in our KPK database:\n\n"
                yield _format_sse_event({"type": "chunk", "text": fallback_heading})
                
                for line in lines:
                    yield _format_sse_event({"type": "chunk", "text": line + "\n\n"})

                full_text = fallback_heading + "\n\n".join(lines)
                yield _format_sse_event({
                    "type": "done",
                    "response": full_text,
                    "properties": db_results,
                })
                return

            else:
                # No properties matched criteria
                yield _format_sse_event({"type": "status", "status": "Preparing suggestions..."})

                no_result_text = (
                    "I couldn't find properties matching all of those requirements in our KPK dataset.\n\n"
                    "You could try increasing your budget, changing the location (e.g. Peshawar, Abbottabad, Mardan), "
                    "or adjusting the property size."
                )
                yield _format_sse_event({"type": "chunk", "text": no_result_text})
                yield _format_sse_event({"type": "done", "response": no_result_text})
                return

        # =====================================================================
        # ROUTE 3: UNSUPPORTED QUERY
        # =====================================================================
        else:
            unsupp = unsupported_request(state)
            unsupp_text = unsupp.get("final_response", "")
            yield _format_sse_event({"type": "chunk", "text": unsupp_text})
            yield _format_sse_event({"type": "done", "response": unsupp_text})
            return

    except Exception as exc:
        yield _format_sse_event({
            "type": "error",
            "message": "Sorry, I couldn't complete your request. Please try again.",
        })
