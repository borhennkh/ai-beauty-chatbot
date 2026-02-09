"""
Chat API Router for Glam Pro AI Beauty Chatbot

Single /chat endpoint that:
1. Classifies intent
2. Routes to appropriate handler
3. Returns response with optional sponsored product
"""

import logging
from fastapi import APIRouter, HTTPException

from app.models.chat_request import ChatRequest
from app.models.chat_response import ChatResponse, SponsoredProduct
from app.core.intent_router import extract_intent_signals
from app.core.intent_classifier import classify_intent
from app.services.llm.ai_service import generate_beauty_advice_with_concern, generate_ai_reply
from app.services.rag_pipeline.page_index_router import route_message
from app.services.rag_pipeline.knowledge_loader import load_knowledge
from app.sponsorship.sponsor_engine import get_sponsor_engine
from app.config_client import get_config_client
from app.utils.logging_utils import LatencyTimer

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["chat"])


# Out of scope response (static, no LLM)
OUT_OF_SCOPE_RESPONSE = (
    "I can only help with beauty and personal care questions, or questions about "
    "using the Glam Pro app. If you have questions about hair, makeup, skincare, "
    "grooming, or the Glam Pro app features, I'd be happy to help!"
)


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Process a chat message through the AI Beauty Assistant.
    
    PRODUCTION-GRADE ARCHITECTURE:
    
    1. STAGE 1: Extract keyword signals (hints only for LLM)
    2. STAGE 2: LLM Intent Classifier (SINGLE SOURCE OF TRUTH)
       - Returns: APP_SUPPORT | BEAUTY_ADVICE | OUT_OF_SCOPE
       - Temperature = 0 (deterministic)
       - Errors fallback to OUT_OF_SCOPE
    3. STAGE 3: Pure routing logic (no AI, no business logic)
       - BEAUTY_ADVICE → Beauty LLM (pure beauty expert)
       - APP_SUPPORT → RAG-based documentation lookup
       - OUT_OF_SCOPE → Static response (no LLM)
    
    STRICT SEPARATION OF CONCERNS:
    - Intent Classifier: ONLY decides intent
    - Router: ONLY routes based on intent  
    - Beauty LLM: ONLY provides beauty advice
    - App Support: ONLY answers from documentation
    - No component duplicates responsibility
    """
    with LatencyTimer() as timer:
        message = request.message.strip()
        user_region = request.user_region or "US"
        
        if not message:
            raise HTTPException(status_code=400, detail="Message cannot be empty")
        
        logger.info(f"Processing chat request: {message[:50]}...")
        
        # STAGE 1: Extract keyword signals (hints only)
        signals = extract_intent_signals(message)
        logger.info(f"Signals extracted: {signals}")
        
        # STAGE 2: LLM classifies intent (final authority)
        intent = await classify_intent(message, signals)
        logger.info(f"Intent classified: {intent}")
        
        # STAGE 3: Route to handler based on intent
        if intent == "OUT_OF_SCOPE":
            return ChatResponse(
                reply=OUT_OF_SCOPE_RESPONSE,
                intent=intent,
                sponsored_product=None
            )
        
        if intent == "APP_SUPPORT":
            # Step 2a: Route to knowledge files using PageIndex
            routing = route_message(message)
            primary_file = routing["primary"]
            secondary_files = routing.get("secondary", [])
            
            # Combine primary + secondary files
            files_to_load = [primary_file] + secondary_files
            logger.info(f"Loading knowledge files: {files_to_load}")
            
            # Step 2b: Load knowledge documentation
            try:
                knowledge_content = load_knowledge(files_to_load)
            except FileNotFoundError as e:
                logger.error(f"Knowledge file not found: {e}")
                return ChatResponse(
                    reply="I'm sorry, I couldn't find the information to answer your question.",
                    intent=intent,
                    sponsored_product=None
                )
            
            # Step 2c: Send to AI with RAG context
            app_support_prompt = f"""You are the Glam Pro App Support Assistant.

You answer questions ONLY using the provided Glam Pro documentation.

DOCUMENTATION:
{knowledge_content}

USER QUESTION:
{message}

Rules:
- Use only the provided documentation context
- Do not guess or invent features
- Do not provide beauty advice
- If the answer is not found in the documentation, respond with:
  "I'm sorry, I couldn't find that information in the Glam Pro documentation."

Tone:
- Clear
- Concise
- Professional

Answer:"""
            
            response_text = await generate_ai_reply(app_support_prompt)
            
            return ChatResponse(
                reply=response_text,
                intent=intent,
                sponsored_product=None  # No sponsorship for app support
            )
        
        # BEAUTY_ADVICE flow
        # Step 2a: Get active concerns from Django
        config_client = get_config_client()
        active_concerns = await config_client.get_concerns()
        
        # Step 2b: Generate beauty advice AND extract concern in one LLM call
        result = await generate_beauty_advice_with_concern(message, active_concerns)
        
        response_text = result.get("advice", "") or ""
        concern = result.get("concern")
        confidence = result.get("confidence") or 0.0
        
        # Ensure confidence is a float
        if confidence is None:
            confidence = 0.0
        
        # Handle fallback if no advice generated
        if not response_text:
            response_text = (
                "I apologize, but I'm having trouble generating a response right now. "
                "Please try again in a moment."
            )
        
        logger.info(f"Concern extracted: {concern} (confidence: {confidence:.2f})")
        
        # Step 3: Select sponsored product (if concern extracted)
        sponsored_product = None
        if concern is not None:
            sponsor_engine = get_sponsor_engine()
            product = await sponsor_engine.select_product(
                concern=concern,
                confidence=confidence,
                user_region=user_region
            )
            
            if product is not None:
                # Convert to response model
                sponsored_product = SponsoredProduct(
                    product_id=product.get("product_id", ""),
                    name=product.get("name", ""),
                    brand=product.get("brand", ""),
                    description=product.get("description", ""),
                    price=product.get("price", ""),
                    discount_code=product.get("discount_code"),
                    image_url=product.get("image_url"),
                    disclosure=product.get("disclosure", "Sponsored")
                )
                logger.info(f"Sponsored product selected: {sponsored_product.product_id}")
        
        # Step 4: Build and return response
        duration = timer.duration_ms if timer.duration_ms is not None else 0.0
        logger.info(f"Request completed in {duration:.0f}ms")
        
        return ChatResponse(
            reply=response_text,
            intent=intent,
            sponsored_product=sponsored_product
        )


@router.get("/health")
async def health_check():
    """Health check endpoint for AI service."""
    config_client = get_config_client()
    django_status = await config_client.is_healthy()
    
    return {
        "status": "healthy",
        "service": "ai-service",
        "django_connection": "ok" if django_status else "unavailable"
    }
