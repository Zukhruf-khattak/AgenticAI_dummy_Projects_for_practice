from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from backend.api.schemas import ChatRequest, ChatResponse
from backend.workflows import run_property_workflow
from backend.workflows.streaming import stream_property_workflow

router = APIRouter(
    prefix="/api/chat",
    tags=["Chat Agent"],
)


@router.post("")
async def chat_with_property_agent(request: ChatRequest, req: Request):
    """Natural-language conversational interface orchestrated by LangGraph workflow with real-time streaming support."""
    user_message = request.message.strip()
    if not user_message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty.",
        )

    accept_header = req.headers.get("accept", "")
    is_streaming = request.stream is True or "text/event-stream" in accept_header

    if is_streaming:
        return StreamingResponse(
            stream_property_workflow(user_message),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            },
        )

    try:
        workflow_reply = run_property_workflow(user_message)
        return ChatResponse(response=workflow_reply)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Workflow encountered an error: {str(exc)}",
        )
