"""
app/services/research_service.py — Research Orchestration Service
=================================================================
Manages the end-to-end execution of research sessions:
1. Spawns asynchronous LangGraph workflow tasks
2. Dispatches real-time agent progression events to SSE clients
3. Stores session progress, source catalogs, verified claims, and final reports
"""

import asyncio
import datetime
import logging
import uuid
from typing import Optional

from app.graph.state import ResearchState
from app.graph.workflow import research_graph
from app.services.event_bus import event_bus

logger = logging.getLogger(__name__)

# Global storage for research sessions during execution
_sessions: dict[str, dict] = {}


class ResearchService:
    """Orchestration service for multi-agent research sessions."""
    
    @classmethod
    def get_session(cls, session_id: str) -> Optional[dict]:
        """Fetch session dictionary by ID."""
        return _sessions.get(session_id)
        
    @classmethod
    def list_sessions(cls) -> list[dict]:
        """List all research sessions ordered by creation date descending."""
        sessions_list = list(_sessions.values())
        sessions_list.sort(key=lambda s: s.get("created_at", ""), reverse=True)
        return sessions_list
        
    @classmethod
    def delete_session(cls, session_id: str) -> bool:
        """Delete a research session."""
        if session_id in _sessions:
            del _sessions[session_id]
            return True
        return False

    @classmethod
    async def start_research_session(
        cls,
        query: str,
        depth: str = "standard",
        document_ids: Optional[list[str]] = None,
        custom_session_id: Optional[str] = None,
    ) -> dict:
        """
        Create and start an asynchronous multi-agent research session.
        """
        session_id = custom_session_id or str(uuid.uuid4())
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        
        session = {
            "id": session_id,
            "query": query,
            "depth": depth,
            "document_ids": document_ids or [],
            "status": "queued",
            "progress": 0,
            "current_agent": None,
            "created_at": now,
            "completed_at": None,
            "sources": [],
            "claims": [],
            "report": None,
            "agent_events": [],
            "error": None,
        }
        _sessions[session_id] = session
        
        # Launch background LangGraph task
        asyncio.create_task(
            cls._run_graph_workflow(
                session_id=session_id,
                query=query,
                depth=depth,
                document_ids=document_ids or [],
            )
        )
        
        return session

    @classmethod
    async def _run_graph_workflow(
        cls,
        session_id: str,
        query: str,
        depth: str,
        document_ids: list[str],
    ) -> None:
        """Execute the LangGraph workflow step-by-step and broadcast events."""
        logger.info(f"Starting LangGraph execution for session {session_id}")
        
        initial_state: ResearchState = {
            "session_id": session_id,
            "query": query,
            "depth": depth,
            "document_ids": document_ids,
            "plan": None,
            "raw_sources": [],
            "analysis": None,
            "fact_check": None,
            "report": None,
            "review": None,
            "iteration_count": 1,
            "status": "planning",
            "current_agent": "planner",
            "progress": 5,
            "error": None,
            "agent_events": [],
            "final_markdown_report": None,
        }
        
        # Send initial started event
        init_event = {
            "agent": "orchestrator",
            "status": "started",
            "message": f"Initialized multi-agent research session for '{query[:60]}...'",
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        }
        await event_bus.publish(session_id, init_event)
        
        try:
            # Stream node updates from LangGraph StateGraph
            async for output in research_graph.astream(initial_state):
                for node_name, node_update in output.items():
                    logger.info(f"Session {session_id} Node Completed: {node_name}")
                    
                    # Update in-memory session
                    session = _sessions.get(session_id)
                    if not session:
                        break
                        
                    if "status" in node_update:
                        session["status"] = node_update["status"]
                    if "progress" in node_update:
                        session["progress"] = node_update["progress"]
                    if "current_agent" in node_update:
                        session["current_agent"] = node_update["current_agent"]
                        
                    # Handle raw sources
                    if "raw_sources" in node_update:
                        session["sources"] = node_update["raw_sources"]
                        
                    # Handle fact check claims
                    if "fact_check" in node_update and node_update["fact_check"]:
                        session["claims"] = [c.model_dump() for c in node_update["fact_check"].claims]
                        
                    # Handle final report
                    if "final_markdown_report" in node_update and node_update["final_markdown_report"]:
                        session["report"] = {
                            "id": str(uuid.uuid4()),
                            "research_session_id": session_id,
                            "content": node_update["final_markdown_report"],
                            "word_count": len(node_update["final_markdown_report"].split()),
                            "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                        }
                        
                    # Dispatch agent events
                    events = node_update.get("agent_events", [])
                    for ev in events:
                        session["agent_events"].append(ev)
                        await event_bus.publish(session_id, ev)
                        
            # Mark completion
            session = _sessions.get(session_id)
            if session:
                session["status"] = "completed"
                session["progress"] = 100
                session["completed_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
                
                final_event = {
                    "agent": "orchestrator",
                    "status": "completed",
                    "message": "Research successfully completed and verified report is ready.",
                    "timestamp": session["completed_at"],
                }
                session["agent_events"].append(final_event)
                await event_bus.publish(session_id, final_event)
                
        except Exception as e:
            logger.error(f"LangGraph execution failed for session {session_id}: {e}", exc_info=True)
            session = _sessions.get(session_id)
            if session:
                session["status"] = "failed"
                session["error"] = str(e)
                fail_event = {
                    "agent": "orchestrator",
                    "status": "failed",
                    "message": f"Research failed: {str(e)}",
                    "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                }
                session["agent_events"].append(fail_event)
                await event_bus.publish(session_id, fail_event)
