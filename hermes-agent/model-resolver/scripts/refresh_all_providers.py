#!/usr/bin/env python3
"""Refresh provider_models_cache.json across every canonical provider.

`hermes model --refresh` only wipes the picker cache and requires a TTY
(it cannot run through a pipe or non-interactive subprocess). This script
calls the same library path the TUI uses and forces a live re-fetch of
every provider's /v1/models.

Usage:
    python3 scripts/refresh_all_providers.py
    python3 scripts/refresh_all_providers.py --grep kimi
    python3 scripts/refresh_all_providers.py --json

Notes:
- TTL is 1h; pass --force to bypass the cache hit anyway.
- Providers with no creds configured (lmstudio, vertex, azure-foundry,
  qwen-oauth, custom) will return 0 models — expected, not an error.
- `fetch_openrouter_models()` returns list[tuple[id, label]], NOT dicts.
  For pricing use `fetch_models_with_pricing(force_refresh=True)`.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERMES_AGENT = "/home/ae/.hermes/hermes-agent"
sys.path.insert(0, HERMES_AGENT)

from hermes_cli.models import (  # noqa: E402
    CANONICAL_PROVIDERS,
    cached_provider_model_ids,
    fetch_models_with_pricing,
)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--grep", help="Filter cached model lists to those containing this substring")
    p.add_argument("--json", action="store_true", help="Emit JSON instead of a table")
    p.add_argument("--pricing", action="store_true", help="Also refresh OpenRouter pricing cache")
    args = p.parse_args()

    results: dict[str, list[str]] = {}
    for entry in CANONICAL_PROVIDERS:
        try:
            results[entry.slug] = cached_provider_model_ids(entry.slug, force_refresh=True)
        except Exception as e:  # noqa: BLE001
            print(f"  ! {entry.slug}: {type(e).__name__}: {e}", file=sys.stderr)
            results[entry.slug] = []

    if args.pricing:
        try:
            fetch_models_with_pricing(force_refresh=True)
        except Exception as e:  # noqa: BLE001
            print(f"  ! pricing refresh: {e}", file=sys.stderr)

    if args.json:
        print(json.dumps(results, indent=2))
        return 0

    print(f"Refreshed {len(results)} providers (TTL=3600s)\n")
    for slug, ids in results.items():
        if args.grep:
            hits = [m for m in ids if args.grep.lower() in m.lower()]
            if hits:
                print(f"  [{slug}] {len(ids)} models, {len(hits)} matching '{args.grep}':")
                for h in hits:
                    print(f"    - {h}")
        else:
            print(f"  {slug:22s} {len(ids):4d} models")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
