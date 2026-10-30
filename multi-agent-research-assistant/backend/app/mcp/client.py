"""
app/mcp/client.py — Model Context Protocol (MCP) Client
========================================================
Client interface for AI agents to discover, validate, and execute
tools via the Model Context Protocol.
"""

import logging
from typing import Any, Optional

from app.mcp.servers.research_mcp_server import mcp_server

logger = logging.getLogger(__name__)


class MCPClient:
    """Client for discovering and invoking MCP tools."""
    
    def __init__(self, server=None):
        self._server = server or mcp_server
        self._cached_tools: Optional[list[dict[str, Any]]] = None
        
    async def get_available_tools(self) -> list[dict[str, Any]]:
        """Discover tools exposed by the MCP server."""
        if self._cached_tools is None:
            self._cached_tools = self._server.list_tools()
            logger.info(f"MCP Client discovered {len(self._cached_tools)} tools.")
        return self._cached_tools
        
    async def call_tool(
        self,
        tool_name: str,
        arguments: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Execute an MCP tool and return the output data.
        
        Args:
            tool_name: The name of the registered MCP tool.
            arguments: Dictionary of arguments conforming to tool's inputSchema.
            
        Returns:
            dict: Result payload containing data or error details.
        """
        logger.info(f"MCP Client executing tool '{tool_name}'", extra={"tool": tool_name})
        response = await self._server.call_tool(tool_name, arguments)
        
        if response.get("isError"):
            error_msg = response.get("content", [{}])[0].get("text", "Unknown MCP error")
            logger.error(f"MCP Tool '{tool_name}' failed: {error_msg}")
            raise RuntimeError(f"MCP Error in '{tool_name}': {error_msg}")
            
        return response.get("data", response)


# Global singleton client
mcp_client = MCPClient()
