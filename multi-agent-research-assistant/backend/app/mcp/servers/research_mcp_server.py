"""
app/mcp/servers/research_mcp_server.py — MCP Research Tool Server
================================================================
Implements a standardized Model Context Protocol (MCP) tool server.
Exposes self-describing research tools:
- search_web: Web search via Tavily/search API
- fetch_url: Clean HTML extraction and sanitization
- save_source: Source persistence
- retrieve_sources: Source catalog retrieval
"""

import json
import logging
from typing import Any, Callable

from app.tools.search import search_web
from app.tools.fetch import fetch_url
from app.services.research_service import ResearchService

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# MCP Tool Schemas (JSON Schema format)
# ---------------------------------------------------------------------------
TOOL_DEFINITIONS = [
    {
        "name": "search_web",
        "description": "Search the live web and return structured search results with URLs, snippets, and relevance scores.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The precise search query string to execute.",
                },
                "max_results": {
                    "type": "integer",
                    "description": "Maximum number of search results to return.",
                    "default": 5,
                },
                "target_domains": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional list of domains to filter or prioritize.",
                },
            },
            "required": ["query"],
        },
    },
    {
        "name": "fetch_url",
        "description": "Retrieve and clean content from a web URL. Strips HTML, scripts, and prompt injection patterns.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The HTTP or HTTPS URL to fetch.",
                },
                "timeout": {
                    "type": "integer",
                    "description": "Request timeout in seconds.",
                    "default": 15,
                },
            },
            "required": ["url"],
        },
    },
    {
        "name": "save_source",
        "description": "Persist a retrieved source record to the research session catalog.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "session_id": {"type": "string"},
                "title": {"type": "string"},
                "url": {"type": "string"},
                "domain": {"type": "string"},
                "content": {"type": "string"},
                "relevance_score": {"type": "number", "default": 0.8},
            },
            "required": ["session_id", "url", "title"],
        },
    },
    {
        "name": "retrieve_sources",
        "description": "Retrieve all stored sources for a specific research session.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "session_id": {
                    "type": "string",
                    "description": "The ID of the research session.",
                },
            },
            "required": ["session_id"],
        },
    },
]


class ResearchMCPServer:
    """MCP Server providing standardized tool discovery and execution."""
    
    def __init__(self):
        self._handlers: dict[str, Callable] = {
            "search_web": self._handle_search_web,
            "fetch_url": self._handle_fetch_url,
            "save_source": self._handle_save_source,
            "retrieve_sources": self._handle_retrieve_sources,
        }
        
    def list_tools(self) -> list[dict[str, Any]]:
        """Return the JSON Schema definitions for all registered tools."""
        return TOOL_DEFINITIONS
        
    async def call_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        """
        Execute an MCP tool by name with arguments.
        
        Returns JSON-RPC style response dict:
            {"content": [{"type": "text", "text": "..."}], "isError": bool}
        """
        handler = self._handlers.get(name)
        if not handler:
            return {
                "content": [{"type": "text", "text": f"Error: Tool '{name}' not found."}],
                "isError": True,
            }
            
        try:
            result = await handler(arguments)
            return {
                "content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}],
                "isError": False,
                "data": result,
            }
        except Exception as e:
            logger.error(f"MCP tool execution failed for '{name}': {e}")
            return {
                "content": [{"type": "text", "text": f"Tool execution error: {str(e)}"}],
                "isError": True,
            }

    async def _handle_search_web(self, args: dict) -> list[dict]:
        query = args.get("query", "")
        max_results = args.get("max_results", 5)
        target_domains = args.get("target_domains")
        return await search_web(query=query, max_results=max_results, target_domains=target_domains)

    async def _handle_fetch_url(self, args: dict) -> dict:
        url = args.get("url", "")
        timeout = args.get("timeout", 15)
        return await fetch_url(url=url, timeout=timeout)

    async def _handle_save_source(self, args: dict) -> dict:
        session_id = args.get("session_id")
        session = ResearchService.get_session(session_id)
        if not session:
            raise ValueError(f"Session '{session_id}' not found.")
            
        source_record = {
            "title": args.get("title", "Saved Source"),
            "url": args.get("url", ""),
            "domain": args.get("domain", "web"),
            "content": args.get("content", ""),
            "relevance_score": args.get("relevance_score", 0.8),
            "source_type": "mcp_source",
        }
        session.setdefault("sources", []).append(source_record)
        return {"status": "saved", "source": source_record}

    async def _handle_retrieve_sources(self, args: dict) -> list[dict]:
        session_id = args.get("session_id")
        session = ResearchService.get_session(session_id)
        if not session:
            raise ValueError(f"Session '{session_id}' not found.")
        return session.get("sources", [])


# Global MCP Server instance
mcp_server = ResearchMCPServer()
