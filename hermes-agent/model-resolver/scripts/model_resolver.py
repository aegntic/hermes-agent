"""Model Resolver - Live OpenRouter model intelligence.

Always fetches the current model list so Hermes stays up to date.
"""

import json
import time
import urllib.request
from typing import Any, Dict, List, Optional

OPENROUTER_MODELS_URL = "https://openrouter.ai/api/v1/models"
_CACHE: Dict[str, Any] = {"data": None, "ts": 0}
_CACHE_TTL = 3600  # 1 hour


def _fetch_models() -> List[Dict]:
    """Fetch live model list from OpenRouter."""
    if _CACHE["data"] and (time.time() - _CACHE["ts"]) < _CACHE_TTL:
        return _CACHE["data"]

    try:
        with urllib.request.urlopen(OPENROUTER_MODELS_URL, timeout=15) as resp:
            data = json.loads(resp.read().decode())
            models = data.get("data", [])
            _CACHE["data"] = models
            _CACHE["ts"] = time.time()
            return models
    except Exception as e:
        print(f"[model-resolver] Warning: could not fetch OpenRouter models: {e}")
        return []


def get_latest_models(limit: int = 20, include_shadow: bool = True) -> List[Dict]:
    """Return the most recently created models with pricing and notes."""
    models = _fetch_models()

    def is_shadow(m: Dict) -> bool:
        mid = m.get("id", "")
        known = ("anthropic/", "google/", "x-ai/", "openai/", "meta-llama/",
                 "mistralai/", "deepseek/", "qwen/")
        return not any(mid.startswith(k) for k in known)

    annotations = {
        "google/gemini-3.5-flash": {
            "description": "Fast, cheap, strong reasoning and tool use",
            "best_for": "High-volume agents, coding, analysis"
        },
        "anthropic/claude-opus-4.7": {
            "description": "Current top-tier reasoning and long context",
            "best_for": "Complex agent workflows, research, deep coding"
        },
        "x-ai/grok-4.3": {
            "description": "Strong reasoning with large context",
            "best_for": "Long-context tasks, technical reasoning"
        },
        "openrouter/owl-alpha": {
            "description": "OpenRouter experimental shadow model",
            "best_for": "Testing unreleased capabilities"
        },
    }

    sorted_models = sorted(models, key=lambda m: m.get("created", 0), reverse=True)

    if not include_shadow:
        sorted_models = [m for m in sorted_models if not is_shadow(m)]

    result = []
    for m in sorted_models[:limit]:
        mid = m.get("id", "")
        pricing = m.get("pricing", {})
        entry = {
            "id": mid,
            "name": m.get("name"),
            "created": m.get("created"),
            "context_length": m.get("context_length"),
            "pricing": {
                "prompt": pricing.get("prompt", "0"),
                "completion": pricing.get("completion", "0"),
            },
            "is_shadow": is_shadow(m),
            "description": annotations.get(mid, {}).get("description", ""),
            "best_for": annotations.get(mid, {}).get("best_for", ""),
        }
        result.append(entry)
    return result


def print_latest_models(limit: int = 15, include_shadow: bool = True):
    """Pretty print the latest models with [%provider] [%cost] and color coding."""
    models = get_latest_models(limit, include_shadow)

    RESET = "\033[0m"
    BOLD = "\033[1m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    CYAN = "\033[96m"
    GRAY = "\033[90m"

    def color_cost(cost: str) -> str:
        try:
            val = float(cost)
            if val == 0:
                return f"{GREEN}${val}{RESET}"
            elif val < 0.5:
                return f"{GREEN}${val}{RESET}"
            elif val < 2:
                return f"{YELLOW}${val}{RESET}"
            else:
                return f"{RED}${val}{RESET}"
        except:
            return cost

    print(f"\n{BOLD}Latest Models{RESET}\n")
    for m in models:
        provider = m["id"].split("/")[0] if "/" in m["id"] else "other"
        p_in = color_cost(m["pricing"]["prompt"])
        p_out = color_cost(m["pricing"]["completion"])

        shadow = f"{GRAY}[shadow]{RESET}" if m["is_shadow"] else ""
        desc = f" — {m['description']}" if m.get("description") else ""

        print(f"{CYAN}[{provider}]{RESET} {BOLD}{m['id']}{RESET} {shadow}")
        print(f"   {p_in} in / {p_out} out | ctx: {m['context_length']}{desc}")
        if m.get("best_for"):
            print(f"   {GRAY}Best for:{RESET} {m['best_for']}")
        print()
