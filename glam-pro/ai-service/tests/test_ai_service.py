"""Test FastAPI AI service"""
import requests
import json

BASE_URL = "http://127.0.0.1:8000"

print("Testing FastAPI AI Service...")
print("=" * 60)

# Test root
try:
    r = requests.get(f"{BASE_URL}/")
    print(f"✓ Root endpoint: {r.status_code}")
    print(f"  {json.dumps(r.json(), indent=2)}")
except Exception as e:
    print(f"✗ Root endpoint failed: {e}")

# Test health
print("\n" + "=" * 60)
try:
    r = requests.get(f"{BASE_URL}/api/health")
    print(f"✓ Health endpoint: {r.status_code}")
    print(f"  {json.dumps(r.json(), indent=2)}")
except requests.exceptions.HTTPError as e:
    print(f"✗ Health endpoint failed: HTTP {e.response.status_code}")
    print(f"  Error: {e.response.text}")
except Exception as e:
    print(f"✗ Health endpoint failed: {e}")

# Test chat with simple message
print("\n" + "=" * 60)
try:
    payload = {"message": "My hair is so dry and damaged"}
    r = requests.post(f"{BASE_URL}/api/chat", json=payload, timeout=30)
    r.raise_for_status()
    print(f"✓ Chat endpoint: {r.status_code}")
    result = r.json()
    print(f"  Intent: {result.get('intent')}")
    print(f"  Response: {result.get('response')[:100]}...")
    if result.get('sponsored_product'):
        print(f"  Product: {result['sponsored_product']['name']}")
except requests.exceptions.HTTPError as e:
    print(f"✗ Chat endpoint failed: HTTP {e.response.status_code}")
    print(f"  Error: {e.response.text[:500]}")
except Exception as e:
    print(f"✗ Chat endpoint failed: {e}")

print("\n" + "=" * 60)
