"""
app/agents/llm_factory.py — LLM Client Factory & Structured Output Runner
========================================================================
Instantiates ChatOpenAI models with structured output validation and
graceful deterministic fallback generation for testing/offline scenarios.
"""

import logging
from typing import Callable, Optional, Type, TypeVar
from pydantic import BaseModel

from langchain_openai import ChatOpenAI
from app.core.config import settings

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)


def is_live_llm_configured() -> bool:
    """Return True if a real OpenAI-compatible API key is configured."""
    key = settings.LLM_API_KEY
    if not key or key == "your-api-key-here" or key.startswith("your-") or key == "change-me":
        return False
    return True


def get_llm(
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None,
) -> ChatOpenAI:
    """Create a configured ChatOpenAI instance."""
    return ChatOpenAI(
        api_key=settings.LLM_API_KEY,
        model=settings.LLM_MODEL,
        base_url=settings.LLM_BASE_URL,
        temperature=temperature if temperature is not None else settings.LLM_TEMPERATURE,
        max_tokens=max_tokens or settings.LLM_MAX_TOKENS,
        timeout=settings.LLM_TIMEOUT,
    )


async def invoke_structured_agent(
    schema: Type[T],
    user_prompt: str,
    system_prompt: str,
    fallback_generator: Callable[[], T],
) -> T:
    """
    Invoke an LLM with structured output (.with_structured_output()).
    
    If the API key is unconfigured or if an API error occurs,
    executes fallback_generator to return a valid schema instance.
    """
    if is_live_llm_configured():
        try:
            llm = get_llm()
            structured_llm = llm.with_structured_output(schema)
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ]
            result = await structured_llm.ainvoke(messages)
            if isinstance(result, schema):
                return result
            elif isinstance(result, dict):
                return schema.model_validate(result)
        except Exception as e:
            logger.warning(f"Live LLM call failed ({e}), using resilient structured agent fallback.")
            
    # Resilient structured fallback
    return fallback_generator()
