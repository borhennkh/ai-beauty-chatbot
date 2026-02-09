"""
Quick test script to debug FastAPI chat endpoint 500 error
"""
import httpx
import json

async def test_chat():
    """Test the chat endpoint directly"""
    url = "http://127.0.0.1:8000/api/chat"
    
    payload = {
        "message": "My hair is so dry and damaged"
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(url, json=payload)
            
            print(f"\n=== RESPONSE STATUS: {response.status_code} ===")
            print(f"\nHeaders:")
            for key, value in response.headers.items():
                print(f"  {key}: {value}")
            
            print(f"\nBody:")
            try:
                body = response.json()
                print(json.dumps(body, indent=2))
            except:
                print(response.text)
                
        except Exception as e:
            print(f"\nERROR: {type(e).__name__}: {str(e)}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_chat())
