"""
Pydantic models for chat responses.
"""

from pydantic import BaseModel
from typing import List, Optional


class SponsoredProduct(BaseModel):
    """
    Sponsored product recommendation.
    
    This model represents a product recommendation from a sponsor.
    Always includes clear disclosure that it's sponsored.
    """
    product_id: str
    name: str
    brand: str
    description: str
    price: str
    discount_code: Optional[str] = None
    image_url: Optional[str] = None
    disclosure: str = "Sponsored"


class ChatResponse(BaseModel):
    """
    Response model for chat endpoint.
    
    Attributes:
        reply: The chatbot's response message (required)
        intent: The classified intent (for debugging)
        confidence: Confidence score for the response (optional)
        sources: List of knowledge base sources (for app support)
        sponsored_product: Optional sponsored product recommendation
    """
    reply: str
    intent: Optional[str] = None
    confidence: float = 0.85
    sources: List[str] = []
    sponsored_product: Optional[SponsoredProduct] = None
