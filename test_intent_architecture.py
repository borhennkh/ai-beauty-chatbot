"""
Test the 3-Stage Intent Classification Architecture

Tests:
1. Beauty advice questions → BEAUTY_ADVICE
2. App support questions → APP_SUPPORT
3. Out-of-scope questions → OUT_OF_SCOPE
"""

import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'glam-pro', 'ai-service'))

from app.core.intent_router import extract_intent_signals
from app.core.intent_classifier import classify_intent


async def test_intent_system():
    """Test the 3-stage intent classification system."""
    
    print("=" * 80)
    print("TESTING 3-STAGE INTENT CLASSIFICATION ARCHITECTURE")
    print("=" * 80)
    print()
    
    # Test cases: (message, expected_intent)
    test_cases = [
        # BEAUTY_ADVICE
        ("What's the best shampoo for dry hair?", "BEAUTY_ADVICE"),
        ("How do I apply winged eyeliner?", "BEAUTY_ADVICE"),
        ("Tips for beard grooming?", "BEAUTY_ADVICE"),
        ("How to strengthen my nails?", "BEAUTY_ADVICE"),
        
        # APP_SUPPORT
        ("How do I cancel my appointment?", "APP_SUPPORT"),
        ("I forgot my password", "APP_SUPPORT"),
        ("How to create a hairdresser account?", "APP_SUPPORT"),
        ("How do I book an appointment?", "APP_SUPPORT"),
        ("Where can I see my profile?", "APP_SUPPORT"),
        
        # OUT_OF_SCOPE
        ("What's the weather today?", "OUT_OF_SCOPE"),
        ("Tell me about quantum physics", "OUT_OF_SCOPE"),
        ("Who won the election?", "OUT_OF_SCOPE"),
        ("I have a skin rash, what is it?", "OUT_OF_SCOPE"),  # Medical
    ]
    
    results = []
    
    for message, expected_intent in test_cases:
        print(f"Message: {message}")
        
        # Stage 1: Extract signals
        signals = extract_intent_signals(message)
        print(f"  Stage 1 - Signals: {signals}")
        
        # Stage 2: LLM classification
        intent = await classify_intent(message, signals)
        print(f"  Stage 2 - Intent: {intent}")
        
        # Verify
        passed = intent == expected_intent
        status = "✓ PASS" if passed else "✗ FAIL"
        results.append(passed)
        
        print(f"  Expected: {expected_intent}")
        print(f"  Result: {status}")
        print()
    
    # Summary
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    passed = sum(results)
    total = len(results)
    print(f"Passed: {passed}/{total}")
    print(f"Success Rate: {passed/total*100:.1f}%")
    
    if passed == total:
        print("\n✓ ALL TESTS PASSED!")
    else:
        print(f"\n✗ {total - passed} TESTS FAILED")
    
    return passed == total


if __name__ == "__main__":
    try:
        success = asyncio.run(test_intent_system())
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
