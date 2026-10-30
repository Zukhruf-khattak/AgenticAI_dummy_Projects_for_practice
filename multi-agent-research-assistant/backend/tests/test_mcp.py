"""
backend/tests/test_mcp.py — Unit Tests for Model Context Protocol (MCP) Subsystem
================================================================================
Validates tool schema discovery, JSON-RPC execution, argument handling,
and error catching for all registered MCP tools.
"""

import pytest
from app.mcp.client import MCPClient, mcp_client
from app.mcp.servers.research_mcp_server import ResearchMCPServer, mcp_server
from app.services.research_service import ResearchService


@pytest.mark.asyncio
async def test_mcp_tool_discovery():
    """Verify that MCP server exposes standard research tools with JSON schemas."""
    tools = await mcp_client.get_available_tools()
    assert isinstance(tools, list)
    assert len(tools) >= 4
    
    tool_names = [t["name"] for t in tools]
    assert "search_web" in tool_names
    assert "fetch_url" in tool_names
    assert "save_source" in tool_names
    assert "retrieve_sources" in tool_names
    
    for tool in tools:
        assert "name" in tool
        assert "description" in tool
        assert "inputSchema" in tool
        assert tool["inputSchema"]["type"] == "object"


@pytest.mark.asyncio
async def test_mcp_call_search_web():
    """Verify calling search_web through MCP Client."""
    result = await mcp_client.call_tool(
        "search_web",
        {"query": "State of artificial intelligence agents", "max_results": 3},
    )
    assert isinstance(result, list)
    assert len(result) >= 1
    assert "title" in result[0]
    assert "url" in result[0]


@pytest.mark.asyncio
async def test_mcp_call_fetch_url():
    """Verify calling fetch_url through MCP Client."""
    result = await mcp_client.call_tool(
        "fetch_url",
        {"url": "https://example.com", "timeout": 5},
    )
    assert isinstance(result, dict)
    assert "url" in result
    assert "success" in result


@pytest.mark.asyncio
async def test_mcp_save_and_retrieve_sources():
    """Verify state persistence via MCP save_source and retrieve_sources tools."""
    # Start a dummy session in service
    session = await ResearchService.start_research_session("MCP persistence verification test")
    session_id = session["id"]
    
    # Save a source via MCP
    save_result = await mcp_client.call_tool(
        "save_source",
        {
            "session_id": session_id,
            "title": "MCP Verified Source",
            "url": "https://modelcontextprotocol.io",
            "domain": "modelcontextprotocol.io",
            "content": "MCP standardizes agent tool integration.",
            "relevance_score": 0.98,
        },
    )
    assert save_result.get("status") == "saved"
    
    # Retrieve sources via MCP
    sources = await mcp_client.call_tool("retrieve_sources", {"session_id": session_id})
    assert isinstance(sources, list)
    assert len(sources) >= 1
    assert any(s.get("url") == "https://modelcontextprotocol.io" for s in sources)


@pytest.mark.asyncio
async def test_mcp_invalid_tool_error_handling():
    """Verify that calling an unknown tool raises a clean RuntimeError."""
    with pytest.raises(RuntimeError) as exc_info:
        await mcp_client.call_tool("nonexistent_tool", {})
    assert "not found" in str(exc_info.value).lower()
