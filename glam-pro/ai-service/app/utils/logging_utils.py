"""
Logging utilities for AI service.
"""

import logging
import time
import uuid
from typing import Optional, Any
from contextvars import ContextVar

logger = logging.getLogger(__name__)

# Context variables for request tracking
_request_id: ContextVar[str] = ContextVar('request_id', default='')
_user_id: ContextVar[str] = ContextVar('user_id', default='')


def generate_request_id() -> str:
    """Generate unique request ID."""
    return str(uuid.uuid4())[:8]


def set_request_context(request_id: str, user_id: str):
    """Set request context for logging."""
    _request_id.set(request_id)
    _user_id.set(user_id)


def get_request_id() -> str:
    """Get current request ID."""
    return _request_id.get()


def log_structured(event: str, **kwargs):
    """Log structured event."""
    request_id = get_request_id()
    user_id = _user_id.get()
    
    log_data = {
        'event': event,
        'request_id': request_id,
        'user_id': user_id,
        **kwargs
    }
    
    logger.info(f"[{request_id}] {event}: {kwargs}")


def log_llm_call(operation: str, duration_ms: float, success: bool, **kwargs):
    """Log LLM call metrics."""
    log_structured(
        event='llm_call',
        operation=operation,
        duration_ms=duration_ms,
        success=success,
        **kwargs
    )


def log_cache_access(cache_type: str, hit: bool, **kwargs):
    """Log cache access."""
    log_structured(
        event='cache_access',
        cache_type=cache_type,
        hit=hit,
        **kwargs
    )


def log_handler_execution(handler: str, duration_ms: float):
    """Log handler execution."""
    log_structured(
        event='handler_execution',
        handler=handler,
        duration_ms=duration_ms
    )


class LatencyTimer:
    """Context manager for timing operations."""
    
    def __init__(self):
        self.start_time: Optional[float] = None
        self.end_time: Optional[float] = None
        self.duration_ms: Optional[float] = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, *args):
        self.end_time = time.time()
        self.duration_ms = (self.end_time - self.start_time) * 1000
    
    async def __aenter__(self):
        self.start_time = time.time()
        return self
    
    async def __aexit__(self, *args):
        self.end_time = time.time()
        self.duration_ms = (self.end_time - self.start_time) * 1000
