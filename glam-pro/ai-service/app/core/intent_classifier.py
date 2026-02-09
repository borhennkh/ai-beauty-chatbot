"""
Intent Classifier Module for Glam Pro AI Beauty Chatbot

Uses local LLM (Ollama / Mistral) to classify intent.
The classifier is the SINGLE SOURCE OF TRUTH for intent routing.
"""

import httpx
import json
import logging
import os

from app.utils.concurrency import with_llm_concurrency_limit
from app.utils.logging_utils import log_llm_call, LatencyTimer

logger = logging.getLogger(__name__)

OLLAMA_URL = os.environ.get('OLLAMA_URL', 'http://localhost:11434')

# Intent classification prompt
INTENT_CLASSIFICATION_PROMPT = """You are an intent classifier for the Glam Pro AI Beauty Assistant chatbot.

Your ONLY job is to classify the user's message into EXACTLY ONE intent category.

INTENT CATEGORIES:

1. APP_SUPPORT
   - Questions about the Glam Pro mobile app features
   - Questions about booking, appointments, scheduling
   - Questions about account, profile, login, password
   - Questions about professional accounts (hairdresser, salon management)
   - Questions about payments, pricing, subscriptions
   - Questions about app navigation, settings, features
   - Questions about messaging, notifications, invitations

2. BEAUTY_ADVICE
   - Questions about hair care, styling, products (dry hair, oily scalp, frizz, damaged hair)
   - Questions about makeup, cosmetics, application
   - Questions about nail care, manicure, pedicure
   - Questions about beard grooming, men's grooming
   - Questions about skincare routines and products (acne, dry skin, wrinkles, dark spots, sensitive skin)
   - Questions about beauty techniques and tips
   - Questions requesting product recommendations for beauty concerns

3. OUT_OF_SCOPE
   - Questions about severe medical conditions requiring doctor diagnosis
   - Questions about non-beauty topics (weather, news, general knowledge)
   - Questions about unrelated services or products
   - Unclear or ambiguous messages that don't fit the above

CLASSIFICATION RULES (STRICT):
- If the message is PRIMARILY about app features → APP_SUPPORT
- If the message is PRIMARILY about beauty advice → BEAUTY_ADVICE
- Common beauty concerns like acne, dry hair, wrinkles, dark spots are BEAUTY_ADVICE (not medical)
- If the message is unclear, severely medical, or off-topic → OUT_OF_SCOPE
- When in doubt between BEAUTY_ADVICE and OUT_OF_SCOPE, choose BEAUTY_ADVICE if it mentions beauty concerns or product requests

KEYWORD SIGNALS (hints only, you decide):
- App support signal detected: {app_support_signal}
- Beauty signal detected: {beauty_signal}

USER MESSAGE:
"{message}"

OUTPUT FORMAT (MANDATORY):
Respond with ONLY valid JSON in this exact format:
{{"intent": "APP_SUPPORT"}}
OR
{{"intent": "BEAUTY_ADVICE"}}
OR
{{"intent": "OUT_OF_SCOPE"}}

No other text. Only the JSON.
"""


async def classify_intent(message: str, signals: dict = None) -> str:
    """
    Classify user message intent using local LLM.
    
    Args:
        message: The user's message to classify
        signals: Optional dictionary with keyword signals (hints):
                 {"app_support_signal": bool, "beauty_signal": bool}
        
    Returns:
        One of: "APP_SUPPORT", "BEAUTY_ADVICE", "OUT_OF_SCOPE"
    """
    async def _make_request():
        try:
            # Default signals if not provided
            if signals is None:
                signals_dict = {
                    "app_support_signal": False,
                    "beauty_signal": False
                }
            else:
                signals_dict = signals
            
            prompt = INTENT_CLASSIFICATION_PROMPT.format(
                message=message,
                app_support_signal=signals_dict.get("app_support_signal", False),
                beauty_signal=signals_dict.get("beauty_signal", False)
            )
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                payload = {
                    "model": "mistral",
                    "prompt": prompt,
                    "stream": False,
                    "format": "json",
                    "options": {
                        "temperature": 0,  # Deterministic
                        "num_predict": 50
                    }
                }
                
                with LatencyTimer() as timer:
                    response = await client.post(
                        f"{OLLAMA_URL}/api/generate",
                        json=payload
                    )
                    
                    if response.status_code != 200:
                        logger.error(f"Ollama error: {response.status_code}")
                        log_llm_call(
                            operation="intent_classification",
                            duration_ms=timer.duration_ms,
                            success=False,
                            status_code=response.status_code
                        )
                        return "OUT_OF_SCOPE"
                    
                    result = response.json()
                    raw_output = result.get("response", "").strip()
                    
                    # Parse JSON
                    try:
                        parsed = json.loads(raw_output)
                        intent = parsed.get("intent", "OUT_OF_SCOPE")
                    except json.JSONDecodeError:
                        logger.warning(f"Failed to parse intent JSON: {raw_output}")
                        intent = "OUT_OF_SCOPE"
                    
                    # Validate intent
                    valid_intents = ["APP_SUPPORT", "BEAUTY_ADVICE", "OUT_OF_SCOPE"]
                    if intent not in valid_intents:
                        logger.warning(f"Invalid intent '{intent}', defaulting to OUT_OF_SCOPE")
                        intent = "OUT_OF_SCOPE"
                    
                    log_llm_call(
                        operation="intent_classification",
                        duration_ms=timer.duration_ms,
                        success=True,
                        intent=intent
                    )
                    
                    return intent
                    
        except Exception as e:
            logger.error(f"Intent classification error: {str(e)}")
            return "OUT_OF_SCOPE"
    
    try:
        return await with_llm_concurrency_limit(_make_request())
    except TimeoutError:
        return "OUT_OF_SCOPE"
