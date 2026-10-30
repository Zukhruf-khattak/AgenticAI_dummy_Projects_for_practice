"""
app/services/event_bus.py — Real-time Event Pub/Sub for SSE
===========================================================
Provides an async queue-based pub/sub broker to broadcast live agent events
from background LangGraph workers directly to connected frontend SSE clients.
"""

import asyncio
import logging
from typing import AsyncGenerator

logger = logging.getLogger(__name__)


class EventBus:
    """In-memory async pub/sub event broker for Server-Sent Events."""
    
    def __init__(self):
        # Map of session_id -> list of asyncio.Queue
        self._subscribers: dict[str, list[asyncio.Queue]] = {}
        
    def subscribe(self, session_id: str) -> asyncio.Queue:
        """Register a new client subscriber queue for a session."""
        queue: asyncio.Queue = asyncio.Queue()
        if session_id not in self._subscribers:
            self._subscribers[session_id] = []
        self._subscribers[session_id].append(queue)
        logger.debug(f"Client subscribed to SSE for session {session_id}")
        return queue
        
    def unsubscribe(self, session_id: str, queue: asyncio.Queue) -> None:
        """Remove a subscriber queue when client disconnects."""
        if session_id in self._subscribers:
            try:
                self._subscribers[session_id].remove(queue)
                if not self._subscribers[session_id]:
                    del self._subscribers[session_id]
            except ValueError:
                pass
                
    async def publish(self, session_id: str, event: dict) -> None:
        """Broadcast an event to all active client queues for a session."""
        if session_id in self._subscribers:
            for queue in self._subscribers[session_id]:
                await queue.put(event)


# Global singleton event bus
event_bus = EventBus()
