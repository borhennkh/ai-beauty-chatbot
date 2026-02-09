"""
Test concern extraction for debugging
"""
import asyncio
import sys
sys.path.insert(0, 'app')

from app.services.llm.ai_service import generate_beauty_advice_with_concern
from app.config_client import get_config_client

async def test():
    client = get_config_client()
    concerns = await client.get_concerns()
    
    print(f"Loaded {len(concerns)} concerns")
    print("\nTesting concern extraction...")
    
    test_messages = [
        "how to repair my oily hair?",
        "I have dry skin what should I use?",
        "I have acne what can help?",
        "best product for frizzy hair",
    ]
    
    for msg in test_messages:
        print(f"\n{'='*60}")
        print(f"Message: {msg}")
        result = await generate_beauty_advice_with_concern(msg, concerns)
        print(f"Concern: {result.get('concern')}")
        print(f"Confidence: {result.get('confidence')}")
        print(f"Advice (first 100 chars): {result.get('advice', '')[:100]}...")

if __name__ == "__main__":
    asyncio.run(test())
