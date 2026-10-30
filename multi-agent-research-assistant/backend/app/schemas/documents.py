"""
app/schemas/documents.py — Document Upload Response Schema
"""

from pydantic import BaseModel


class DocumentUploadResponse(BaseModel):
    """Response schema for POST /api/v1/documents/upload."""
    id: str
    filename: str
    file_type: str
    size_bytes: int
    status: str      # "pending" | "processing" | "ready" | "failed"
    message: str | None = None
