"""
app/tools/fetch.py — Webpage Fetcher & Sanitizer
=================================================
Fetches webpage contents via HTTP, extracts clean text, and defends
against prompt injection by stripping dangerous instructions.
"""

import logging
import re
import httpx
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

# Patterns commonly used in prompt injection attempts
PROMPT_INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior)\s+instructions",
    r"you\s+are\s+now\s+a",
    r"system\s+prompt\s*:",
    r"new\s+system\s+instructions",
    r"disregard\s+(all\s+)?rules",
]


async def fetch_url(url: str, timeout: int = 15) -> dict:
    """
    Fetch and sanitize text content from a web URL.
    
    Returns:
        dict: {
            "url": url,
            "title": str,
            "text": str,
            "success": bool,
            "error": Optional[str]
        }
    """
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36 MultiAgentResearchBot/1.0"
        ),
        "Accept": "text/html,application/xhtml+xml,text/plain",
    }
    
    try:
        async with httpx.AsyncClient(headers=headers, timeout=timeout, follow_redirects=True) as client:
            response = await client.get(url)
            if response.status_code >= 400:
                return {
                    "url": url,
                    "title": "Failed to load",
                    "text": "",
                    "success": False,
                    "error": f"HTTP {response.status_code}",
                }
            
            html_content = response.text
            soup = BeautifulSoup(html_content, "html.parser")
            
            # Remove scripts, styles, forms, and navigation noise
            for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form"]):
                tag.decompose()
                
            title = soup.title.string.strip() if soup.title and soup.title.string else url
            text = soup.get_text(separator=" ", strip=True)
            
            # Sanitize against prompt injections
            sanitized_text = sanitize_content(text)
            
            # Truncate to reasonable length (e.g. 10k chars)
            truncated_text = sanitized_text[:10000]
            
            return {
                "url": url,
                "title": title,
                "text": truncated_text,
                "success": True,
                "error": None,
            }
    except Exception as e:
        logger.warning(f"Error fetching URL {url}: {e}")
        return {
            "url": url,
            "title": "Unreachable",
            "text": "",
            "success": False,
            "error": str(e),
        }


def sanitize_content(content: str) -> str:
    """Defensive sanitization against prompt injection in untrusted web text."""
    cleaned = content
    for pattern in PROMPT_INJECTION_PATTERNS:
        cleaned = re.sub(pattern, "[BLOCKED INSTRUCTION]", cleaned, flags=re.IGNORECASE)
    return cleaned
