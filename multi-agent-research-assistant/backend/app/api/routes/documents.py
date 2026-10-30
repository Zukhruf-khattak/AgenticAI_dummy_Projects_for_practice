"""
app/api/routes/documents.py — Document Upload & RAG Endpoints
=============================================================
Handles document uploads, text extraction (PDF, DOCX, TXT), chunking,
and indexing into the vector store for RAG.
"""

import logging
import uuid
from typing import Optional

from fastapi import APIRouter, HTTPException, UploadFile, File, status

from app.core.config import settings
from app.rag.chunker import chunk_text
from app.rag.document_loader import extract_text_from_file
from app.rag.vector_store import get_vector_store
from app.schemas.documents import DocumentUploadResponse

logger = logging.getLogger(__name__)

router = APIRouter()

MAX_FILE_SIZE_BYTES = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024

ALLOWED_EXTENSIONS = {"pdf", "docx", "doc", "txt", "md", "csv"}

# In-memory document catalog
_documents_store: dict[str, dict] = {}


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Upload a document for RAG processing",
)
async def upload_document(
    file: UploadFile = File(..., description="Document to upload (PDF, TXT, DOCX, MD)"),
) -> DocumentUploadResponse:
    """
    Upload and index a document into the RAG pipeline.
    """
    filename = file.filename or "document.txt"
    ext = filename.lower().split(".")[-1] if "." in filename else ""
    
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported file extension '{ext}'. Allowed: {', '.join(ALLOWED_EXTENSIONS)}",
        )
        
    content = await file.read()
    file_size = len(content)
    
    if file_size > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Maximum size: {settings.MAX_UPLOAD_SIZE_MB}MB",
        )
        
    if file_size == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty",
        )
        
    doc_id = str(uuid.uuid4())
    
    try:
        # 1. Extract text from binary
        text = extract_text_from_file(content, filename)
        if not text:
            raise ValueError("Could not extract any readable text from document.")
            
        # 2. Split into semantic chunks
        chunks = chunk_text(text, metadata={"filename": filename, "doc_id": doc_id})
        
        # 3. Index chunks into vector store
        vector_store = get_vector_store()
        indexed_count = await vector_store.add_document_chunks(doc_id, chunks)
        
        doc_entry = {
            "id": doc_id,
            "filename": filename,
            "file_type": ext,
            "size_bytes": file_size,
            "status": "ready",
            "chunks_count": indexed_count,
        }
        _documents_store[doc_id] = doc_entry
        
        logger.info(
            "Document successfully processed and indexed for RAG",
            extra={"doc_id": doc_id, "filename": filename, "chunks": indexed_count}
        )
        
        return DocumentUploadResponse(
            id=doc_id,
            filename=filename,
            file_type=ext,
            size_bytes=file_size,
            status="ready",
            message=f"Document processed successfully. {indexed_count} chunks indexed for RAG.",
        )
    except Exception as e:
        logger.error(f"Failed to process document {filename}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing document: {str(e)}",
        )


@router.get(
    "",
    summary="List all uploaded RAG documents",
)
async def list_documents():
    """List all uploaded documents available for RAG."""
    return {"documents": list(_documents_store.values()), "total": len(_documents_store)}


@router.delete(
    "/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a document and its indexed vectors",
)
async def delete_document(document_id: str):
    """Delete a document from catalog and vector store."""
    if document_id not in _documents_store:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {document_id} not found",
        )
        
    get_vector_store().delete_document(document_id)
    del _documents_store[document_id]
