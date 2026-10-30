"""
app/api/routes/research.py — Research Session Endpoints
========================================================
Manages the lifecycle of research sessions, connects to the LangGraph
multi-agent workflow, and streams live events via Server-Sent Events (SSE).
"""

import asyncio
import json
import logging
from typing import Optional

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import StreamingResponse

from app.schemas.research import (
    ResearchCreateRequest,
    ResearchSessionResponse,
    ResearchStatusResponse,
    ResearchListResponse,
)
from app.services.event_bus import event_bus
from app.services.research_service import ResearchService

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "",
    response_model=ResearchSessionResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Start a new multi-agent research session",
)
async def create_research_session(
    request: ResearchCreateRequest,
) -> ResearchSessionResponse:
    """
    Create and start a new multi-agent research session.
    Returns 202 Accepted immediately while the LangGraph workflow runs asynchronously.
    """
    session = await ResearchService.start_research_session(
        query=request.query,
        depth=getattr(request, "depth", "standard") or "standard",
        document_ids=getattr(request, "document_ids", []) or [],
    )
    
    logger.info(
        "Research session initiated",
        extra={"research_id": session["id"], "query": request.query[:60]}
    )
    
    return ResearchSessionResponse(
        id=session["id"],
        query=session["query"],
        status=session["status"],
        created_at=session["created_at"],
        message="Multi-agent research workflow launched."
    )


@router.get(
    "",
    response_model=ResearchListResponse,
    summary="List all research sessions",
)
async def list_research_sessions() -> ResearchListResponse:
    """Return all research sessions ordered by timestamp."""
    sessions = ResearchService.list_sessions()
    return ResearchListResponse(
        sessions=[
            ResearchSessionResponse(
                id=s["id"],
                query=s["query"],
                status=s.get("status", "queued"),
                created_at=s.get("created_at", ""),
            )
            for s in sessions
        ],
        total=len(sessions),
    )


@router.get(
    "/{research_id}",
    summary="Get full research session details",
)
async def get_research_session(research_id: str):
    """Get full details of a specific research session including sources and report."""
    session = ResearchService.get_session(research_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Research session {research_id} not found",
        )
    return session


@router.get(
    "/{research_id}/status",
    response_model=ResearchStatusResponse,
    summary="Get research status and progress",
)
async def get_research_status(research_id: str) -> ResearchStatusResponse:
    """Get the current progress and active agent of a research session."""
    session = ResearchService.get_session(research_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Research session {research_id} not found",
        )
    
    return ResearchStatusResponse(
        id=research_id,
        status=session.get("status", "queued"),
        progress=session.get("progress", 0),
        current_agent=session.get("current_agent"),
        sources_found=len(session.get("sources", [])),
    )


@router.get(
    "/{research_id}/report",
    summary="Get the final synthesized research report",
)
async def get_research_report(research_id: str):
    """Retrieve the generated markdown report for a completed session."""
    session = ResearchService.get_session(research_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Research session {research_id} not found",
        )
    
    report = session.get("report")
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report is not yet generated for this session",
        )
    return report


@router.get(
    "/{research_id}/export/html",
    summary="Export the synthesized research report as a standalone printable HTML page",
)
async def export_research_report_html(research_id: str):
    """
    Generate a styled, printable HTML document suitable for saving as PDF or printing.
    """
    from fastapi.responses import HTMLResponse
    session = ResearchService.get_session(research_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Research session {research_id} not found",
        )
        
    report = session.get("report")
    if not report or not report.get("content"):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report is not yet generated for this session",
        )
        
    content_raw = report.get("content", "")
    # Simple line-break and markdown heading formatting for standalone HTML
    import html
    escaped_title = html.escape(session.get("query", "Research Report"))
    
    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{escaped_title} — Multi-Agent Research Report</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            line-height: 1.65;
            color: #1a202c;
            max-width: 850px;
            margin: 40px auto;
            padding: 0 24px;
        }}
        h1, h2, h3, h4 {{ color: #0f172a; margin-top: 1.8em; font-weight: 700; }}
        h1 {{ font-size: 26px; border-bottom: 2px solid #e2e8f0; padding-bottom: 12px; margin-top: 0; }}
        h2 {{ font-size: 20px; border-bottom: 1px solid #f1f5f9; padding-bottom: 6px; }}
        h3 {{ font-size: 16px; }}
        hr {{ border: 0; border-top: 1px solid #e2e8f0; margin: 28px 0; }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; font-size: 14px; }}
        th, td {{ border: 1px solid #cbd5e1; padding: 10px 12px; text-align: left; }}
        th {{ background-color: #f8fafc; font-weight: 600; }}
        ul, ol {{ padding-left: 24px; }}
        li {{ margin-bottom: 6px; }}
        .badge {{ display: inline-block; background: #e0f2fe; color: #0369a1; padding: 3px 8px; border-radius: 6px; font-size: 12px; font-weight: 600; margin-bottom: 16px; }}
        .footer {{ margin-top: 50px; font-size: 12px; color: #64748b; text-align: center; border-top: 1px solid #e2e8f0; padding-top: 20px; }}
        @media print {{
            body {{ max-width: 100%; margin: 0; padding: 12mm; }}
            .no-print {{ display: none; }}
        }}
    </style>
</head>
<body>
    <div class="no-print" style="margin-bottom: 20px; text-align: right;">
        <button onclick="window.print()" style="background: #2563eb; color: white; border: none; padding: 8px 16px; border-radius: 8px; font-weight: 600; cursor: pointer;">
            Print / Save as PDF
        </button>
    </div>
    <div class="badge">Verified Autonomous Multi-Agent Synthesis</div>
    <div style="white-space: pre-wrap;">{html.escape(content_raw)}</div>
    <div class="footer">
        Generated by Multi-Agent Research Assistant · Autonomous LangGraph + MCP Architecture
    </div>
</body>
</html>"""
    return HTMLResponse(content=html_doc)


@router.get(
    "/{research_id}/sources",
    summary="Get all retrieved sources for a research session",
)
async def get_research_sources(research_id: str):
    """Retrieve all indexed web and document sources for a session."""
    session = ResearchService.get_session(research_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Research session {research_id} not found",
        )
    return {"sources": session.get("sources", []), "total": len(session.get("sources", []))}


@router.get(
    "/{research_id}/stream",
    summary="Stream real-time research progress via Server-Sent Events (SSE)",
)
async def stream_research_events(research_id: str):
    """
    Server-Sent Events (SSE) stream for live agent timeline updates.
    """
    session = ResearchService.get_session(research_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Research session {research_id} not found",
        )

    async def event_generator():
        queue = event_bus.subscribe(research_id)
        
        # 1. Replay past events first (so refreshed or late-connecting clients get full history)
        for past_event in session.get("agent_events", []):
            yield f"data: {json.dumps(past_event)}\n\n"
            
        # If session is already completed or failed, close stream
        if session.get("status") in ("completed", "failed"):
            return
            
        # 2. Stream live events as they arrive from LangGraph agents
        try:
            while True:
                try:
                    event = await asyncio.wait_for(queue.get(), timeout=30.0)
                    yield f"data: {json.dumps(event)}\n\n"
                    
                    if event.get("status") in ("completed", "failed") and event.get("agent") == "orchestrator":
                        break
                except asyncio.TimeoutError:
                    # Keep-alive heartbeat ping
                    yield ": ping\n\n"
        finally:
            event_bus.unsubscribe(research_id, queue)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.delete(
    "/{research_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a research session",
)
async def delete_research_session(research_id: str):
    """Delete a research session and all associated data."""
    success = ResearchService.delete_session(research_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Research session {research_id} not found",
        )
    logger.info("Research session deleted", extra={"research_id": research_id})
