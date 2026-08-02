import os
import json
import requests

FLOWITH_TOKEN = None
TOKEN_PATH = os.path.expanduser("~/.hermes/flowith_token")


def load_token():
    """Load Flowith creds from token file."""
    global FLOWITH_TOKEN
    if os.path.exists(TOKEN_PATH):
        try:
            with open(TOKEN_PATH) as f:
                data = json.load(f)
            FLOWITH_TOKEN = data.get("api_key") or data.get("token")
        except:
            pass
    return FLOWITH_TOKEN


def save_token(token):
    """Save Flowith creds to token file."""
    with open(TOKEN_PATH, "w") as f:
        json.dump({"api_key": token}, f)
    global FLOWITH_TOKEN
    FLOWITH_TOKEN = token


# -- Knowledge API (secondary, fast fallback for KB queries) --

def query_api(messages, kb_list=None, model="gpt-4.1-mini", stream=False):
    """
    Direct Knowledge Retrieval API call.
    Prefer browser automation for project/flow/chat extraction.
    """
    token = FLOWITH_TOKEN or load_token()
    if not token:
        return {"error": "No token found. Run flowith login first."}

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Host": "edge.flowith.net"
    }
    payload = {
        "messages": messages,
        "model": model,
        "stream": stream
    }
    if kb_list:
        payload["kb_list"] = kb_list

    resp = requests.post(
        "https://edge.flowith.net/external/use/seek-knowledge/seek",
        headers=headers,
        json=payload,
        stream=stream
    )
    return resp.json() if not stream else _parse_stream(resp)


def _parse_stream(response):
    final = ""
    seeds = []
    for line in response.iter_lines():
        if line:
            decoded = line.decode("utf-8")
            if decoded.startswith("data:"):
                try:
                    data = json.loads(decoded[5:])
                    if data.get("tag") == "final":
                        final = data.get("content", "")
                    elif data.get("tag") == "seeds":
                        seeds.extend(data.get("content", []))
                except:
                    continue
    return {"content": final, "seeds": seeds}


# -- Browser Automation Strategy (primary for full workspace access) --

BROWSER_STRATEGY = """
## Flowith Browser Automation Plan

### Login
1. Navigate to https://try.flowith.io
2. Click "Sign in" button
3. Enter email + password from ~/.hermes/flowith_token
4. Wait for dashboard to load

### Extract Projects / Flows
1. Navigate to https://try.flowith.io
2. Look for "Projects" or "Workspace" sidebar entry
3. For each project:
   - Open the project
   - Scroll through the canvas fully (infinite canvas — scroll in all directions)
   - Extract ALL visible node content, including node labels, prompts, and AI responses
   - Click into each node to expand full content
   - Capture any branching/line connections
   - Save structured output

### Extract Knowledge Garden
1. Navigate to Knowledge Garden section
2. List all knowledge bases
3. For each knowledge base:
   - Query the most important seeds
   - Extract metadata (created date, source, etc.)

### Extract Agent Neo History
1. Navigate to Agent Neo section (if available in UI)
2. List all past Neo tasks
3. For each task:
   - Open the task
   - Extract Recipe steps, tool calls, and final output

### Extract Chat History
1. Check for any general chat sections
2. Scroll through and extract all messages
3. Capture attachments/files

### Save Extracted Data
Save all extracted content as structured JSON to ~/.hermes/flowith_data/

## Key UX Behaviors to Handle
- Infinite canvas: scroll progressively, watch for lazy loading
- Nodes: click to expand, use "reference" feature to see connections
- Sidebar navigation: may need to toggle between views
- Modals/popups: close any that block content visibility
- Rate limiting: pace interactions (~1 per 2 seconds)
"""