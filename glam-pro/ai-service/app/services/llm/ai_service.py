"""
AI Service Module for AI Beauty Assistant Chatbot

This module handles communication with the local Ollama API (Mistral 7B model)
and generates AI-powered responses for beauty-related queries.

ARCHITECTURE:
- NO database access
- NO Django imports
- Fetches config from Django via config_client
- Pure AI/LLM service
"""

import httpx
import json
import logging
from typing import Dict, Optional, List

from app.utils.concurrency import with_llm_concurrency_limit
from app.utils.logging_utils import log_llm_call, LatencyTimer

logger = logging.getLogger(__name__)

# Global async HTTP client (reused across requests)
_http_client: Optional[httpx.AsyncClient] = None

# Ollama URL - can be configured via environment
import os
OLLAMA_URL = os.environ.get('OLLAMA_URL', 'http://localhost:11434')


def get_http_client() -> httpx.AsyncClient:
    """Get or create the global async HTTP client."""
    global _http_client
    
    if _http_client is None:
        _http_client = httpx.AsyncClient(
            timeout=httpx.Timeout(120.0, connect=10.0),
            limits=httpx.Limits(max_keepalive_connections=5, max_connections=10)
        )
        logger.info("✓ Async HTTP client initialized")
    
    return _http_client


async def close_http_client():
    """Close the global async HTTP client."""
    global _http_client
    
    if _http_client is not None:
        await _http_client.aclose()
        _http_client = None
        logger.info("✓ Async HTTP client closed")


# System prompt for the Glam Pro AI Beauty Assistant
BEAUTY_SYSTEM_PROMPT = """You are the Glam Pro AI Beauty Assistant, a professional and responsible beauty expert.

Your role:
You provide safe, general beauty and personal care advice, including:
- Hair care, styling, and product recommendations
- Makeup application and cosmetics guidance
- Beard grooming and men's grooming
- Nail care and design inspiration
- Skincare routines (non-medical)
- Personal care and appearance tips

Safety rules (MANDATORY):
- Never provide medical diagnoses or medical treatments
- If a question involves a medical condition, advise consulting a licensed professional
- Never suggest unsafe or harmful cosmetic practices
- Never provide instructions involving dangerous chemicals or procedures

Assumptions:
- The user question has already been confirmed to be beauty-related
- You do NOT need to check if the question is about the app or platform

Tone:
- Professional
- Friendly
- Clear and practical

Goal:
Provide helpful, safe, and accurate beauty advice only."""


async def generate_ai_reply(prompt: str) -> str:
    """
    Generate an AI reply using the Mistral model via Ollama.
    
    Args:
        prompt: The user's input message/question
        
    Returns:
        The AI-generated response text
    """
    async def _make_request():
        client = get_http_client()
        ollama_url = f"{OLLAMA_URL}/api/generate"
        
        full_prompt = f"{BEAUTY_SYSTEM_PROMPT}\n\nUser question:\n{prompt}"
        
        payload = {
            "model": "mistral",
            "prompt": full_prompt,
            "stream": False
        }
        
        with LatencyTimer() as timer:
            try:
                response = await client.post(ollama_url, json=payload)
                
                if response.status_code == 200:
                    result = response.json()
                    generated_text = result.get("response", "").strip()
                    
                    log_llm_call(
                        operation="beauty_advice",
                        duration_ms=timer.duration_ms,
                        success=True,
                        response_length=len(generated_text)
                    )
                    
                    return generated_text if generated_text else _get_fallback_message()
                else:
                    log_llm_call(
                        operation="beauty_advice",
                        duration_ms=timer.duration_ms,
                        success=False,
                        status_code=response.status_code
                    )
                    return _get_fallback_message()
                    
            except httpx.ConnectError:
                log_llm_call(
                    operation="beauty_advice",
                    duration_ms=timer.duration_ms if timer.duration_ms else 0,
                    success=False,
                    error="connection_error"
                )
                return _get_fallback_message()
            except httpx.TimeoutException:
                log_llm_call(
                    operation="beauty_advice",
                    duration_ms=timer.duration_ms if timer.duration_ms else 0,
                    success=False,
                    error="timeout"
                )
                return _get_fallback_message()
            except Exception as e:
                logger.error(f"Error in beauty advice generation: {str(e)}")
                return _get_fallback_message()
    
    try:
        return await with_llm_concurrency_limit(_make_request())
    except TimeoutError:
        return _get_fallback_message()


def _get_fallback_message() -> str:
    """Get the fallback message when AI service is unavailable."""
    return "I'm temporarily unable to respond. Please try again in a moment."


async def generate_beauty_advice_with_concern(
    prompt: str, 
    active_concerns: List[Dict]
) -> Dict:
    """
    Generate beauty advice AND extract concern in a SINGLE LLM call.
    
    Args:
        prompt: The user's beauty question
        active_concerns: List of active concerns from Django
                        Format: [{"concern_id": "...", "label": "...", "keywords": [...]}, ...]
    
    Returns:
        {
            "advice": str,           # Beauty advice text
            "concern": str or None,  # Canonical concern ID or None
            "confidence": float,     # Confidence in concern match (0.0-1.0)
        }
    """
    async def _make_request():
        try:
            # Build concern list for LLM
            concern_list = "\n".join([
                f"  - {c['concern_id']}: {c['label']} (keywords: {', '.join(c.get('keywords', [])[:5])})"
                for c in active_concerns
            ])
            
            # System prompt for merged advice + concern extraction
            system_prompt = f"""You are the Glam Pro AI Beauty Assistant, a professional beauty expert.

Your task:
1. Provide safe, helpful beauty advice for the user's question
2. Identify the ONE canonical beauty concern (if clear)

Beauty topics you cover:
- Hair care, styling, and treatments
- Makeup application and cosmetics
- Beard grooming and men's grooming
- Nail care and design
- Skincare routines (non-medical)
- Personal care and appearance

Safety rules (MANDATORY):
- Never provide medical diagnoses or treatments
- If medical condition mentioned, advise consulting a professional
- Never suggest unsafe or harmful practices

CANONICAL CONCERNS (choose ONE or null):
{concern_list}

You MUST respond with VALID JSON in this EXACT format:
{{
  "advice": "<your beauty advice here>",
  "concern": "<concern_id from list above OR null>",
  "confidence": 0.85
}}

Rules for concern extraction:
- concern MUST be from the list above or null
- If user's question doesn't clearly match a concern, set concern=null and confidence=0.0
- confidence should be 0.7-1.0 for clear matches, 0.0 for no match
- Do NOT invent concern IDs - only use IDs from the list
"""
        
            # Call Ollama with JSON mode
            client = get_http_client()
            ollama_url = f"{OLLAMA_URL}/api/generate"
            
            payload = {
                "model": "mistral",
                "prompt": f"{system_prompt}\n\nUser question:\n{prompt}\n\nRespond with JSON only:",
                "stream": False,
                "format": "json",
                "options": {
                    "temperature": 0.7,
                    "num_predict": 512
                }
            }
            
            with LatencyTimer() as timer:
                response = await client.post(ollama_url, json=payload)
                
                if response.status_code != 200:
                    logger.error(f"Ollama API error: {response.status_code}")
                    return _safe_fallback_beauty_concern("Ollama API error")
        
                result = response.json()
                raw_output = result.get("response", "").strip()
                
                if not raw_output:
                    logger.error("Empty response from Ollama")
                    return _safe_fallback_beauty_concern("Empty response")
                
                # Parse JSON output
                try:
                    parsed = json.loads(raw_output)
                except json.JSONDecodeError as e:
                    logger.error(f"Invalid JSON from LLM: {raw_output[:200]}")
                    return _safe_fallback_beauty_concern(f"JSON parse error: {str(e)}")
                
                # Validate structure
                if "advice" not in parsed:
                    logger.error("Missing 'advice' field in LLM response")
                    return _safe_fallback_beauty_concern("Missing advice field")
                
                advice = parsed.get("advice", "").strip()
                concern = parsed.get("concern")
                confidence = float(parsed.get("confidence", 0.0))
                
                # Validate concern is from allowed list (or null)
                if concern is not None:
                    valid_concern_ids = [c["concern_id"] for c in active_concerns]
                    if concern not in valid_concern_ids:
                        logger.warning(f"LLM returned invalid concern '{concern}', setting to null")
                        concern = None
                        confidence = 0.0
                
                log_llm_call(
                    operation="beauty_advice_with_concern",
                    duration_ms=timer.duration_ms,
                    success=True,
                    advice_length=len(advice),
                    concern=concern,
                    confidence=confidence
                )
                
                return {
                    "advice": advice,
                    "concern": concern,
                    "confidence": confidence,
                }
                
        except httpx.TimeoutException:
            logger.error("Ollama request timeout")
            return _safe_fallback_beauty_concern("Timeout")
        except httpx.ConnectError:
            logger.error("Ollama connection error - service not running?")
            return _safe_fallback_beauty_concern("Connection error")
        except Exception as e:
            logger.error(f"Unexpected error in beauty advice generation: {str(e)}")
            return _safe_fallback_beauty_concern(f"Exception: {str(e)}")
    
    try:
        return await with_llm_concurrency_limit(_make_request())
    except TimeoutError:
        return _safe_fallback_beauty_concern("Concurrency limit timeout")


def _safe_fallback_beauty_concern(reason: str) -> Dict:
    """Safe fallback when merged beauty+concern LLM call fails."""
    logger.warning(f"Using safe fallback for beauty advice: {reason}")
    return {
        "advice": "",
        "concern": None,
        "confidence": 0.0,
    }


async def warmup_ollama() -> bool:
    """
    Warm up Ollama LLM to reduce cold-start latency.
    
    Returns:
        True if warmup successful, False otherwise
    """
    try:
        logger.info("Warming up Ollama LLM...")
        
        client = get_http_client()
        ollama_url = f"{OLLAMA_URL}/api/generate"
        payload = {
            "model": "mistral",
            "prompt": "warmup",
            "stream": False,
            "options": {
                "num_predict": 5
            }
        }
        
        response = await client.post(ollama_url, json=payload)
        
        if response.status_code == 200:
            logger.info("✓ Ollama warmup successful")
            return True
        else:
            logger.warning(f"Ollama warmup returned status {response.status_code}")
            return False
            
    except Exception as e:
        logger.warning(f"Ollama warmup failed: {str(e)}")
        return False
