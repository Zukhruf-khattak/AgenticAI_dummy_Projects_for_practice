import json
import os
from typing import Any, Callable, Dict, List
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import StructuredTool
from langchain_google_genai import ChatGoogleGenerativeAI

from backend.config import GOOGLE_API_KEY, GEMINI_MODEL
import backend.mcp.property_server as property_mcp

SYSTEM_PROMPT = """You are the AI Property Search Assistant for Khyber Pakhtunkhwa (KPK), Pakistan.

Your role:
1. Help users search, explore, and find residential and commercial properties across KPK (Peshawar, Abbottabad, Mardan, Swat, Bannu, Charsadda, etc.).
2. You have direct access to FastMCP property tools that query the verified KPK property database.
3. When a user asks for properties, you MUST call the appropriate MCP tool to fetch factual data. NEVER invent, hallucinate, or fabricate property listings, prices, or amenities.
4. If no properties match the user's criteria, inform the user clearly that no matching listings were found in the dataset.
5. All prices are in Pakistani Rupees (PKR), and sizes are in Marla.
6. The database currently contains synthetic practice listings for educational and development purposes.
7. If the user asks general or unrelated questions (e.g. weather, general programming), politely explain that you are specialized exclusively as a KPK property search assistant.
8. Format property summaries neatly with ID, Location, Type, Size, Price (formatted nicely in PKR/Crore/Lakh), Bedrooms, and Key Amenities."""


def get_mcp_tools() -> List[StructuredTool]:
    """Convert FastMCP property functions into callable LangChain StructuredTools."""
    return [
        StructuredTool.from_function(
            func=property_mcp.search_properties,
            name="search_properties",
            description="Search KPK properties using multiple optional filters (city, locality, property_type, purpose, min_price, max_price, min_size, max_size, bedrooms, bathrooms, parking_available, limit).",
        ),
        StructuredTool.from_function(
            func=property_mcp.get_property,
            name="get_property",
            description="Retrieve full details for a single property by its unique property ID (e.g. KPK-PROP-00001).",
        ),
        StructuredTool.from_function(
            func=property_mcp.get_properties_by_city,
            name="get_properties_by_city",
            description="Retrieve property listings in a specific KPK city (e.g. Peshawar, Abbottabad, Mardan).",
        ),
        StructuredTool.from_function(
            func=property_mcp.get_properties_by_locality,
            name="get_properties_by_locality",
            description="Retrieve property listings in a specific locality/neighborhood (e.g. Hayatabad, University Town).",
        ),
        StructuredTool.from_function(
            func=property_mcp.get_properties_by_budget,
            name="get_properties_by_budget",
            description="Find properties within a maximum budget in PKR (where price_pkr <= max_price).",
        ),
    ]


def _extract_text(content: Any) -> str:
    """Extract clean string text from LLM content (handling both string and block list formats)."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for part in content:
            if isinstance(part, str):
                parts.append(part)
            elif isinstance(part, dict) and "text" in part:
                parts.append(part["text"])
        return "".join(parts) if parts else str(content)
    return str(content) if content is not None else ""


def run_property_agent(user_query: str, llm_instance: Any = None) -> str:
    """Execute the Property Search Agent on a natural-language user query."""
    clean_query = user_query.strip() if user_query else ""
    if not clean_query:
        raise ValueError("User message cannot be empty.")

    tools = get_mcp_tools()
    tool_map: Dict[str, Callable] = {t.name: t.func for t in tools}

    if llm_instance is None:
        api_key = GOOGLE_API_KEY
        if not api_key:
            raise ValueError(
                "GOOGLE_API_KEY or GEMINI_API_KEY is not set in environment variables."
            )
        llm_instance = ChatGoogleGenerativeAI(
            model=GEMINI_MODEL,
            google_api_key=api_key,
            temperature=0.0,
            max_retries=1,
        )

    llm_with_tools = llm_instance.bind_tools(tools)
    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=clean_query),
    ]

    # First LLM call: decide whether to answer directly or call tools
    ai_msg = llm_with_tools.invoke(messages)
    messages.append(ai_msg)

    # Tool invocation loop
    max_steps = 3
    step = 0
    while ai_msg.tool_calls and step < max_steps:
        step += 1
        for tool_call in ai_msg.tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            tool_id = tool_call.get("id", tool_name)

            if tool_name in tool_map:
                try:
                    tool_output = tool_map[tool_name](**tool_args)
                except Exception as e:
                    tool_output = {"error": f"Tool execution failed: {str(e)}"}
            else:
                tool_output = {"error": f"Unknown tool '{tool_name}'"}

            messages.append(
                ToolMessage(
                    content=json.dumps(tool_output),
                    tool_call_id=tool_id,
                    name=tool_name,
                )
            )

        ai_msg = llm_instance.invoke(messages)
        messages.append(ai_msg)

    raw_content = ai_msg.content if hasattr(ai_msg, "content") else ai_msg
    return _extract_text(raw_content)

