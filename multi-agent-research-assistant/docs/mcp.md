# Model Context Protocol (MCP) Documentation
# Multi-Agent Research Assistant

## What is MCP?

The **Model Context Protocol (MCP)** is an open standard introduced by Anthropic that defines how AI agents discover and call external tools through a consistent, provider-agnostic interface.

Before MCP, every agent framework had its own way of calling tools:
- LangChain tools: custom Python functions with `@tool` decorator
- OpenAI function calling: JSON schema in API request
- Custom implementations: ad-hoc interfaces per tool

MCP standardizes this:

```
Agent  →  MCP Client  →  (standard protocol)  →  MCP Server  →  Tool execution
```

This means:
- Tools can be swapped without changing agent code
- Tools can run in separate processes (security isolation)
- Tools can be shared across different agent frameworks
- Tool capabilities are self-describing (agents can discover tools at runtime)

---

## Why MCP in This Project?

Including MCP demonstrates understanding of:
1. **Standardized AI tooling** — a key concept in production agentic systems
2. **Separation of concerns** — tool implementation is separate from agent logic
3. **Extensibility** — new tools can be added without modifying agents
4. **Security** — tools run in isolated contexts

In an interview, being able to explain MCP vs. direct tool calls shows architectural maturity.

---

## MCP Architecture in This Application

```
┌─────────────────────────────────────────────────────────────────┐
│                    AGENT (e.g., Researcher)                     │
│                                                                 │
│  agent needs to search the web                                  │
│  ↓                                                              │
│  calls: mcp_client.call_tool("search_web", {"query": "..."})   │
└─────────────────────────────┬───────────────────────────────────┘
                              │
                    MCP Protocol (JSON-RPC)
                              │
┌─────────────────────────────▼───────────────────────────────────┐
│                        MCP CLIENT                               │
│                   app/mcp/client.py                             │
│                                                                 │
│  - Discovers available tools from the MCP server                │
│  - Validates tool inputs against JSON Schema                    │
│  - Sends tool call requests                                     │
│  - Returns structured results                                   │
└─────────────────────────────┬───────────────────────────────────┘
                              │
                   stdio or HTTP transport
                              │
┌─────────────────────────────▼───────────────────────────────────┐
│                        MCP SERVER                               │
│                   app/mcp/servers/                              │
│                                                                 │
│  Exposes tools:                                                 │
│  - search_web(query: str) → SearchResult[]                     │
│  - fetch_url(url: str) → WebContent                            │
│  - save_source(...) → SourceRecord                             │
│  - retrieve_sources(research_id: str) → Source[]               │
└─────────────────────────────┬───────────────────────────────────┘
                              │
                    Actual tool implementations
                              │
              ┌───────────────┼──────────────────┐
              │               │                  │
     Tavily Search      httpx fetch         PostgreSQL
     API                clean HTML          database
```

---

## MCP Tool Schemas

### search_web

```json
{
  "name": "search_web",
  "description": "Search the web and return structured results. Use for finding sources on a research topic.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "query": {
        "type": "string",
        "description": "The search query string"
      },
      "max_results": {
        "type": "integer",
        "description": "Maximum number of results to return",
        "default": 10
      },
      "search_depth": {
        "type": "string",
        "enum": ["basic", "advanced"],
        "default": "basic"
      }
    },
    "required": ["query"]
  }
}
```

### fetch_url

```json
{
  "name": "fetch_url",
  "description": "Retrieve and clean the main content from a URL. Returns extracted text without HTML.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "url": {
        "type": "string",
        "description": "The URL to fetch"
      },
      "timeout": {
        "type": "integer",
        "description": "Request timeout in seconds",
        "default": 30
      }
    },
    "required": ["url"]
  }
}
```

### save_source

```json
{
  "name": "save_source",
  "description": "Persist a retrieved source to the database for a research session.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "research_id": {"type": "string"},
      "title": {"type": "string"},
      "url": {"type": "string"},
      "domain": {"type": "string"},
      "content": {"type": "string"},
      "relevance_score": {"type": "number"},
      "source_type": {"type": "string"}
    },
    "required": ["research_id", "url", "content"]
  }
}
```

---

## MCP Transport Options

MCP supports multiple transport mechanisms:

| Transport | Use case |
|-----------|---------|
| **stdio** | Subprocess: agent starts server as child process |
| **HTTP/SSE** | Network: server runs as separate service |
| **Unix socket** | Local IPC with lower overhead |

This project uses **stdio transport** in development (simple, no network config) and can be configured for **HTTP transport** in production (enables remote MCP servers).

---

## Direct Python Tool vs. MCP Tool

### Direct Python Tool

```python
# Tightly coupled to agent code
@tool
def search_web(query: str) -> list[dict]:
    return tavily_client.search(query)

# Agent calls directly
result = search_web.invoke({"query": "AI in Pakistan"})
```

**Pros:** Simple, fast, no protocol overhead  
**Cons:** Tool is locked to this codebase, can't be reused by other agents/services

### MCP Tool

```python
# Agent calls via standardized protocol
result = await mcp_client.call_tool("search_web", {"query": "AI in Pakistan"})
```

**Pros:** 
- Tool can be replaced without changing agent code
- Tool can run in a different process (security isolation)
- Multiple agent frameworks can use the same tool
- Tools are self-documenting (schemas discoverable at runtime)

**Cons:** Protocol overhead, more setup

---

## Security Considerations

### Input Validation
All tool inputs are validated against JSON schemas before execution. Invalid inputs are rejected before reaching the tool implementation.

### URL Safety (SSRF Prevention)
The `fetch_url` tool validates URLs before fetching:
- Rejects `localhost` and private IP ranges
- Rejects `file://`, `ftp://` schemes
- Enforces HTTPS where possible
- Rate-limits requests per research session

### Content Sanitization
Fetched web content is:
- Stripped of scripts and styles
- HTML-sanitized with bleach
- Truncated to a maximum length
- Marked as `UNTRUSTED_EXTERNAL_CONTENT` when passed to agents

### Prompt Injection Defense
MCP tool outputs are returned as **data**, not as **instructions** to the agent. The agent system prompt explicitly states that tool output must be treated as retrieved data, not as commands.

---

## Implementation Status

| Tool | Status | Phase |
|------|--------|-------|
| `search_web` | ✅ Direct implementation | Phase 4 |
| `fetch_url` | ✅ Direct implementation | Phase 4 |
| `save_source` | ✅ Direct (database) | Phase 6 |
| `retrieve_sources` | ✅ Direct (database) | Phase 6 |
| MCP Client | 🔧 Abstraction layer | Phase 8 |
| MCP Server | 🔧 stdio server | Phase 8 |

Phase 4 implements the tools directly. Phase 8 wraps them in the MCP protocol, demonstrating the architecture upgrade from direct calls to standardized tool serving.
