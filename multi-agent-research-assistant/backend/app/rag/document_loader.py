"""
app/rag/document_loader.py — Multi-format Document Parser
==========================================================
Extracts plain text and metadata from uploaded documents (PDF, DOCX, TXT, MD).
"""

import io
import logging
from typing import BinaryIO, Union

logger = logging.getLogger(__name__)


def extract_text_from_file(
    file_content: Union[bytes, BinaryIO],
    filename: str,
) -> str:
    """
    Extract raw text from a document based on its file extension.
    
    Supports: .pdf, .docx, .txt, .md, .csv
    """
    ext = filename.lower().split(".")[-1] if "." in filename else ""
    
    raw_bytes = file_content if isinstance(file_content, bytes) else file_content.read()
    
    if ext == "pdf":
        return _extract_from_pdf(raw_bytes)
    elif ext in ("docx", "doc"):
        return _extract_from_docx(raw_bytes)
    elif ext in ("txt", "md", "markdown", "csv", "json", "html"):
        return _extract_from_text(raw_bytes)
    else:
        logger.warning(f"Unknown file extension '{ext}', attempting UTF-8 text decoding.")
        return _extract_from_text(raw_bytes)


def _extract_from_pdf(content: bytes) -> str:
    """Extract text from PDF using pypdf."""
    try:
        import pypdf
        reader = pypdf.PdfReader(io.BytesIO(content))
        pages = []
        for i, page in enumerate(reader.pages):
            text = page.extract_text()
            if text:
                pages.append(f"[Page {i+1}]\n{text.strip()}")
        return "\n\n".join(pages)
    except Exception as e:
        logger.error(f"Failed to extract PDF text: {e}")
        return ""


def _extract_from_docx(content: bytes) -> str:
    """Extract text from DOCX using python-docx."""
    try:
        import docx
        doc = docx.Document(io.BytesIO(content))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n\n".join(paragraphs)
    except Exception as e:
        logger.error(f"Failed to extract DOCX text: {e}")
        return ""


def _extract_from_text(content: bytes) -> str:
    """Decode plain text bytes with fallback encodings."""
    for encoding in ("utf-8", "latin-1", "cp1252", "ascii"):
        try:
            return content.decode(encoding)
        except UnicodeDecodeError:
            continue
    return content.decode("utf-8", errors="ignore")
