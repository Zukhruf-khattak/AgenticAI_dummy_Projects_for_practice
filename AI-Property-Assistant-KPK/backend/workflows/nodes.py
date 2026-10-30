import re
from typing import Any, Dict, List, Optional
from backend.workflows.state import PropertyWorkflowState
from backend.agents.property_agent import run_property_agent
from backend.agents.document_agent import run_document_agent


# Common KPK Cities and Localities for deterministic extraction
KPK_CITIES = [
    "Peshawar",
    "Abbottabad",
    "Mardan",
    "Swat",
    "Bannu",
    "Charsadda",
    "Kohat",
    "Haripur",
    "Nowshera",
    "D.I. Khan",
    "Dera Ismail Khan",
    "Swabi",
    "Mansehra",
]

KPK_LOCALITIES = [
    "Hayatabad",
    "University Town",
    "Regi Model Town",
    "Warsak Road",
    "Ring Road",
    "G.T. Road",
    "Cantt",
    "DHA",
    "City Center",
    "Mandian",
    "Supply",
    "Jadoon Phase 1",
    "Jadoon Phase 2",
    "Kakul Road",
    "Sheikh Maltoon",
    "Mingora",
    "Saidu Sharif",
    "Bannu City",
]

PROPERTY_TYPES = [
    "House",
    "Flat",
    "Apartment",
    "Plot",
    "Commercial",
    "Upper Portion",
    "Lower Portion",
    "Farmhouse",
    "Penthouse",
]

# Keywords that indicate knowledge base / RAG queries
KNOWLEDGE_KEYWORDS = [
    "document",
    "documents",
    "verify",
    "verification",
    "check before",
    "buying guide",
    "buying process",
    "how to buy",
    "steps to buy",
    "procedure",
    "registry",
    "bayaanama",
    "fard",
    "malkiat",
    "inteqal",
    "mutation",
    "allotment",
    "possession letter",
    "encumbrance",
    "noc",
    "tax",
    "taxes",
    "stamp duty",
    "cvt",
    "fbr",
    "difference between",
    "what is residential",
    "what is commercial",
    "factors to consider",
    "guidelines",
    "legal",
    "patwari",
    "token money",
    "biyana",
    "earnest money",
    "measurement",
    "sqft in marla",
    "how many marla in kanal",
    "what is a marla",
    "what is a kanal",
    "bylaws",
    "pda approval",
    "tma approval",
]

PROPERTY_SEARCH_KEYWORDS = [
    "find",
    "show",
    "search",
    "looking for",
    "need",
    "available",
    "for sale",
    "for rent",
    "under",
    "below",
    "budget",
    "bedroom",
    "bedrooms",
    "bath",
    "bathrooms",
    "marla house",
    "marla plot",
    "marla flat",
    "kanal house",
    "kanal plot",
    "crore",
    "lakh",
    "lac",
    "price",
    "listing",
    "listings",
    "property",
    "properties",
    "kpk-prop",
    "tell me about",
    "detail",
    "details",
    "info",
    "information",
    "house",
    "flat",
    "plot",
    "apartment",
    "commercial",
]


def _extract_budget(text: str) -> Optional[float]:
    """Parse budget constraints such as 'under 3 crore', '2.5 crore', '50 lakh', 'PKR 25000000'."""
    text_lower = text.lower()

    # Match "X crore" or "X cr"
    crore_match = re.search(r"(\d+(?:\.\d+)?)\s*(?:crore|cr)", text_lower)
    if crore_match:
        return float(crore_match.group(1)) * 10_000_000

    # Match "X lakh" or "X lac"
    lakh_match = re.search(r"(\d+(?:\.\d+)?)\s*(?:lakh|lac)", text_lower)
    if lakh_match:
        return float(lakh_match.group(1)) * 100_000

    # Match raw numeric price like "under 25000000" or "price 15000000"
    raw_match = re.search(r"(?:under|below|max|budget|price|pkr|rs\.?)\s*:?\s*(\d{5,10})", text_lower)
    if raw_match:
        return float(raw_match.group(1))

    return None


def _extract_size_marla(text: str) -> Optional[float]:
    """Extract property size in Marla from queries mentioning Marla or Kanal."""
    text_lower = text.lower()

    # Match "X kanal" -> 1 Kanal = 20 Marla
    kanal_match = re.search(r"(\d+(?:\.\d+)?)\s*kanal", text_lower)
    if kanal_match:
        return float(kanal_match.group(1)) * 20.0

    # Match "X marla"
    marla_match = re.search(r"(\d+(?:\.\d+)?)\s*marla", text_lower)
    if marla_match:
        return float(marla_match.group(1))

    return None


def _extract_requirements(text: str) -> List[str]:
    """Extract notable amenities or constraints such as bedrooms, gas, parking."""
    text_lower = text.lower()
    reqs: List[str] = []

    # Bedrooms
    bed_match = re.search(r"(\d+)\s*(?:bed|bedroom|bhk)", text_lower)
    if bed_match:
        reqs.append(f"{bed_match.group(1)} bedrooms")

    # Bathrooms
    bath_match = re.search(r"(\d+)\s*(?:bath|bathroom)", text_lower)
    if bath_match:
        reqs.append(f"{bath_match.group(1)} bathrooms")

    # Amenities
    if "parking" in text_lower or "garage" in text_lower or "car porch" in text_lower:
        reqs.append("parking")
    if "gas" in text_lower or "sui gas" in text_lower:
        reqs.append("gas")
    if "electricity" in text_lower or "bijli" in text_lower:
        reqs.append("electricity")
    if "garden" in text_lower or "lawn" in text_lower:
        reqs.append("garden")
    if "solar" in text_lower:
        reqs.append("solar")
    if "servant" in text_lower:
        reqs.append("servant quarter")
    if "security" in text_lower or "cctv" in text_lower:
        reqs.append("security")

    return reqs


# =====================================================================
# Workflow Nodes
# =====================================================================


def parse_request(state: PropertyWorkflowState) -> Dict[str, Any]:
    """Extract structured entities (property_id, location, type, size, budget, requirements) from user query."""
    query = state.get("user_query", "").strip()

    # Property ID extraction (e.g. KPK-PROP-00003, KPK-PROP-99999)
    prop_id_match = re.search(r"KPK-PROP-\d{5}", query, re.IGNORECASE)
    detected_prop_id = prop_id_match.group(0).upper() if prop_id_match else None

    # Location extraction
    detected_location: Optional[str] = None
    for loc in KPK_LOCALITIES + KPK_CITIES:
        if re.search(rf"\b{re.escape(loc)}\b", query, re.IGNORECASE):
            detected_location = loc
            break

    # Property type extraction
    detected_type: Optional[str] = None
    for ptype in PROPERTY_TYPES:
        if re.search(rf"\b{re.escape(ptype)}\b", query, re.IGNORECASE):
            detected_type = ptype
            break

    # Purpose extraction
    detected_purpose: Optional[str] = None
    query_lower = query.lower()
    if any(w in query_lower for w in ["rent", "renting", "kiraya", "tenant"]):
        detected_purpose = "For Rent"
    elif any(w in query_lower for w in ["sale", "buy", "purchase", "buying", "kharidna"]):
        detected_purpose = "For Sale"

    # Budget & Size & Requirements
    detected_budget = _extract_budget(query)
    detected_size = _extract_size_marla(query)
    detected_reqs = _extract_requirements(query)

    return {
        "property_id": detected_prop_id,
        "location": detected_location,
        "property_type": detected_type,
        "purpose": detected_purpose,
        "budget": detected_budget,
        "size_marla": detected_size,
        "requirements": detected_reqs,
    }


def coordinator(state: PropertyWorkflowState) -> Dict[str, Any]:
    """Determine workflow intent and route to property_search, document_rag, or unsupported."""
    query = state.get("user_query", "").lower()

    # Direct property ID lookup
    if state.get("property_id"):
        return {
            "intent": "property_search",
            "selected_agent": "property_search",
        }

    # Check for Knowledge Base / RAG intent first
    is_knowledge_query = any(kw in query for kw in KNOWLEDGE_KEYWORDS)
    if is_knowledge_query and not (
        state.get("budget") or (state.get("location") and state.get("size_marla"))
    ):
        return {
            "intent": "document_rag",
            "selected_agent": "document_rag",
        }

    # Check for Property Listing Search intent
    has_extracted_data = bool(
        state.get("property_id")
        or state.get("location")
        or state.get("property_type")
        or state.get("budget")
        or state.get("size_marla")
    )
    has_search_keyword = any(kw in query for kw in PROPERTY_SEARCH_KEYWORDS)

    if has_extracted_data or has_search_keyword:
        return {
            "intent": "property_search",
            "selected_agent": "property_search",
        }

    # If the query is knowledge-related even with some overlap
    if is_knowledge_query:
        return {
            "intent": "document_rag",
            "selected_agent": "document_rag",
        }

    return {
        "intent": "unsupported",
        "selected_agent": "none",
    }


def property_search(state: PropertyWorkflowState) -> Dict[str, Any]:
    """Invoke the Property Search Agent with automatic FastMCP fallback if LLM is rate-limited."""
    user_query = state.get("user_query", "")
    prop_id = state.get("property_id")
    try:
        agent_result = run_property_agent(user_query)
        return {
            "tool_results": agent_result,
            "error": None,
        }
    except Exception as exc:
        err_str = str(exc)
        import backend.mcp.property_server as property_mcp

        # Specific property ID lookup fallback
        if prop_id:
            try:
                p = property_mcp.get_property(prop_id)
                if isinstance(p, dict) and "error" not in p and p.get("property_id"):
                    price = p.get("price_pkr", 0)
                    if price >= 10_000_000:
                        price_fmt = f"PKR {price / 10_000_000:.2f} Crore"
                    elif price >= 100_000:
                        price_fmt = f"PKR {price / 100_000:.2f} Lakh"
                    else:
                        price_fmt = f"PKR {price:,}"

                    parking_str = "Available" if p.get("parking_available") else "Not available"
                    summary = (
                        f"**{p.get('title', 'Property Listing')}** ({p.get('property_id')})\n\n"
                        f"• **Location:** {p.get('locality', '')}, {p.get('city')}, Khyber Pakhtunkhwa\n"
                        f"• **Type:** {p.get('property_type')} ({p.get('purpose', 'For Sale')})\n"
                        f"• **Size:** {p.get('size_marla')} Marla ({p.get('area_sqft', '')} sq ft)\n"
                        f"• **Price:** {price_fmt}\n"
                        f"• **Bedrooms:** {p.get('bedrooms', 'N/A')} | **Bathrooms:** {p.get('bathrooms', 'N/A')}\n"
                        f"• **Parking:** {parking_str} ({p.get('parking_spaces', 0)} spaces)\n"
                        f"• **Status:** {p.get('status', 'Available')} | **Verification:** {p.get('verification_status', 'Unverified')}\n"
                        f"• **Description:** {p.get('description', 'N/A')}"
                    )
                    return {"tool_results": summary, "error": None}
                else:
                    return {
                        "tool_results": f"Could not find property with ID {prop_id} in the KPK property database.",
                        "error": None,
                    }
            except Exception:
                pass

        # Graceful fallback on LLM rate-limits or quota exhaustion
        if any(k in err_str for k in ["429", "RESOURCE_EXHAUSTED", "Quota", "quota", "Too Many Requests"]):
            city = state.get("location")
            p_type = state.get("property_type")
            budget = state.get("budget")
            size = state.get("size_marla")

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
                lines = [f"I found {len(db_results)} properties matching your requirements in KPK:\n"]
                for p in db_results:
                    price = p.get("price_pkr", 0)
                    if price >= 10_000_000:
                        price_fmt = f"PKR {price / 10_000_000:.2f} Crore"
                    elif price >= 100_000:
                        price_fmt = f"PKR {price / 100_000:.2f} Lakh"
                    else:
                        price_fmt = f"PKR {price:,}"

                    parking_str = "Available" if p.get("parking_available") else "Not specified"
                    lines.append(
                        f"• [{p.get('property_id')}] {p.get('size_marla', '')} Marla {p.get('property_type', 'Property')} in {p.get('locality', '')}, {p.get('city')}\n"
                        f"  Price: {price_fmt} | Beds: {p.get('bedrooms', 'N/A')} | Baths: {p.get('bathrooms', 'N/A')} | Parking: {parking_str}\n"
                    )
                return {"tool_results": "\n".join(lines), "error": None}
            else:
                # If exact filters yield no items, fetch city-level or type-level alternatives
                try:
                    alt_results = property_mcp.search_properties(city=city, property_type=p_type, limit=3) if city else []
                    if not alt_results and city:
                        alt_results = property_mcp.search_properties(city=city, limit=3)
                except Exception:
                    alt_results = []

                if alt_results:
                    lines = [
                        f"I couldn't find properties matching all of those exact requirements.\n\n"
                        f"Here are alternative listings in {city or 'KPK'}:\n"
                    ]
                    for p in alt_results:
                        price = p.get("price_pkr", 0)
                        price_fmt = f"PKR {price / 10_000_000:.2f} Crore" if price >= 10_000_000 else f"PKR {price:,}"
                        parking_str = "Available" if p.get("parking_available") else "Not specified"
                        lines.append(
                            f"• [{p.get('property_id')}] {p.get('size_marla')} Marla {p.get('property_type')} in {p.get('locality', '')}, {p.get('city')}\n"
                            f"  Price: {price_fmt} | Beds: {p.get('bedrooms', 'N/A')} | Baths: {p.get('bathrooms', 'N/A')} | Parking: {parking_str}\n"
                        )
                    return {"tool_results": "\n".join(lines), "error": None}

                return {
                    "tool_results": (
                        "I couldn't find properties matching all of those requirements in our KPK dataset.\n\n"
                        "You could try increasing your budget, changing the location, or adjusting the property size."
                    ),
                    "error": None,
                }

        return {
            "tool_results": None,
            "error": f"Property search error: {err_str}",
        }


def document_rag(state: PropertyWorkflowState) -> Dict[str, Any]:
    """Invoke the Document RAG Agent with vector retriever fallback if LLM is rate-limited."""
    user_query = state.get("user_query", "")
    try:
        rag_result = run_document_agent(user_query)
        return {
            "tool_results": rag_result,
            "retrieved_documents": [rag_result],
            "error": None,
        }
    except Exception as exc:
        err_str = str(exc)
        try:
            from backend.rag.retriever import retrieve_knowledge
            from backend.agents.document_agent import _generate_fallback_summary
            docs = retrieve_knowledge(user_query, k=3)
            fallback_text = _generate_fallback_summary(user_query, docs)
            return {"tool_results": fallback_text, "retrieved_documents": [fallback_text], "error": None}
        except Exception:
            pass

        return {
            "tool_results": None,
            "retrieved_documents": None,
            "error": f"Document RAG error: {err_str}",
        }


def unsupported_request(state: PropertyWorkflowState) -> Dict[str, Any]:
    """Handle out-of-scope requests cleanly without invoking tools or retriever."""
    message = (
        "This request is outside the current property-search and knowledge-base capabilities. "
        "I can assist you with searching properties across Khyber Pakhtunkhwa (KPK) or answering "
        "questions about property buying guides, verification procedures, and property documents."
    )
    return {
        "final_response": message,
        "tool_results": None,
        "error": None,
    }


def validate_results(state: PropertyWorkflowState) -> Dict[str, Any]:
    """Validate whether property search or RAG returned usable results or an error."""
    tool_results = state.get("tool_results")
    error = state.get("error")

    if error:
        return {"error": error}

    if not tool_results or not str(tool_results).strip():
        return {
            "error": "No results were generated for your request.",
        }

    return {"error": None}


def generate_response(state: PropertyWorkflowState) -> Dict[str, Any]:
    """Synthesize the final user response based on workflow state with clean user-friendly messaging."""
    # If final_response is already populated (e.g. unsupported request), retain it
    if state.get("final_response"):
        return {"final_response": state["final_response"]}

    error = state.get("error")
    if error:
        user_msg = f"I encountered an issue processing your request: {error}. Please try again."
        return {"final_response": user_msg}

    # Return the clean factual output from property agent or document agent
    tool_results = state.get("tool_results", "")
    return {
        "final_response": str(tool_results),
    }


