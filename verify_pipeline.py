import asyncio
import httpx
import json

async def test_chat_sse():
    url = "http://localhost:8000/api/v1/chat"
    params = {
        "query": "how is my portfolio doing?",
        "user_id": "usr_001",
        "session_id": "test_session_1"
    }
    
    print(f"Testing SSE endpoint: {url}")
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            async with client.stream("GET", url, params=params) as response:
                if response.status_code != 200:
                    print(f"Error: Status code {response.status_code}")
                    return
                
                async for line in response.aiter_lines():
                    if line.startswith("event:"):
                        print(f"Event: {line[6:].strip()}")
                    elif line.startswith("data:"):
                        data = line[5:].strip()
                        try:
                            # Try to pretty print JSON data
                            parsed = json.loads(data)
                            print(f"Data: {json.dumps(parsed, indent=2)}")
                        except:
                            print(f"Data: {data}")
                        print("-" * 20)
    except Exception as e:
        print(f"Connection failed: {e}")

if __name__ == "__main__":
    # Note: This script assumes the server is running on localhost:8000
    # You can start the server with: uvicorn src.main:app --reload
    print("This script requires the FastAPI server to be running.")
    print("Run: uvicorn src.main:app --reload in another terminal.")
    # asyncio.run(test_chat_sse())
