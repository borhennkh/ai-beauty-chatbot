"""
LLM Concurrency Controls - Prevent Ollama Overload

This module provides:
- Semaphore-based concurrency limiting for LLM calls
- Graceful degradation when overloaded
"""

import asyncio
import logging
from typing import Optional, Callable, Any

logger = logging.getLogger(__name__)

# Global semaphore for LLM concurrency control
_llm_semaphore: Optional[asyncio.Semaphore] = None

# Default: Max 4 concurrent LLM calls
DEFAULT_MAX_CONCURRENT_LLM_CALLS = 4


async def initialize_llm_semaphore(max_concurrent: int = DEFAULT_MAX_CONCURRENT_LLM_CALLS):
    """
    Initialize the global LLM semaphore.
    
    Should be called at application startup (async context).
    
    Args:
        max_concurrent: Maximum concurrent LLM calls allowed (default: 4)
    """
    global _llm_semaphore
    _llm_semaphore = asyncio.Semaphore(max_concurrent)
    logger.info(f"✓ LLM semaphore initialized: max_concurrent={max_concurrent}")


def get_llm_semaphore() -> asyncio.Semaphore:
    """
    Get the global LLM semaphore.
    
    Returns:
        asyncio.Semaphore for LLM concurrency control
        
    Raises:
        RuntimeError: If semaphore not initialized
    """
    if _llm_semaphore is None:
        raise RuntimeError(
            "LLM semaphore not initialized. "
            "Call initialize_llm_semaphore() at startup."
        )
    return _llm_semaphore


async def with_llm_concurrency_limit(coro: Any) -> Any:
    """
    Execute a coroutine with LLM concurrency limiting.
    
    Args:
        coro: Coroutine to execute
        
    Returns:
        Result of the coroutine
        
    Raises:
        TimeoutError: If waiting too long for semaphore
    """
    semaphore = get_llm_semaphore()
    
    try:
        async with asyncio.timeout(30):  # Wait max 30s for slot
            async with semaphore:
                return await coro
    except asyncio.TimeoutError:
        logger.warning("LLM concurrency limit timeout - too many pending requests")
        raise TimeoutError("Too many concurrent LLM requests")
