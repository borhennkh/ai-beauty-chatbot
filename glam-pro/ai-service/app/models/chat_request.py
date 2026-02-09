"""
Pydantic models for chat requests.
"""

from pydantic import BaseModel
from typing import Optional


class ChatRequest(BaseModel):
    """
    Request model for chat endpoint.
    
    Attributes:
        message: User's question or input message (required)
        user_id: Unique identifier for the user (optional)
        user_region: User's geographic region for sponsor matching (optional)
    """
    message: str
    user_id: Optional[str] = None
    user_region: Optional[str] = "US"
