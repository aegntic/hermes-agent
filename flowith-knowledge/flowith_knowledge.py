import os
import json
import requests
from typing import List, Dict, Any, Optional, Generator

FLOWITH_API_KEY = os.getenv("FLOWITH_API_KEY")
BASE_URL = "https://edge.flowith.net"

HEADERS = {
    "Authorization": f"Bearer {FLOWITH_API_KEY}",
    "Content-Type": "application/json",
    "Host": "edge.flowith.net"
}

def query_knowledge(
    messages: List[Dict[str, str]],
    kb_list: Optional[List[str]] = None,
    model: str = "gpt-4.1-mini",
    stream: bool = False
) -> Dict[str, Any]:
    """Query Flowith Knowledge Garden."""
    payload = {
        "messages": messages,
        "model": model,
        "stream": stream
    }
    if kb_list:
        payload["kb_list"] = kb_list

    endpoint = f"{BASE_URL}/external/use/seek-knowledge/seek"
    response = requests.post(endpoint, headers=HEADERS, json=payload, stream=stream)

    if stream:
        return _handle_stream(response)
    else:
        return response.json()

def _handle_stream(response):
    """Parse Flowith streaming format."""
    final_content = ""
    seeds = []
    for line in response.iter_lines():
        if line:
            decoded = line.decode("utf-8")
            if decoded.startswith("data:"):
                try:
                    data = json.loads(decoded[5:])
                    if data.get("tag") == "final":
                        final_content = data.get("content", "")
                    elif data.get("tag") == "seeds":
                        seeds.extend(data.get("content", []))
                except:
                    continue
    return {"content": final_content, "seeds": seeds}

def extract_artifacts(query: str, limit: int = 30) -> List[Dict]:
    """
    Specialized function to extract previous artifacts, projects, and generated content
    from your Flowith Knowledge Garden.
    """
    messages = [
        {"role": "user", "content": f"Extract and list all my previous artifacts, projects, flows, generated content, and important notes. Focus on: {query}"}
    ]
    result = query_knowledge(messages, stream=False)
    return result.get("seeds", []) if isinstance(result, dict) else []