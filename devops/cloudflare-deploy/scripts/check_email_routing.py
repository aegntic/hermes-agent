#!/usr/bin/env python3
"""
Check Cloudflare Email Routing configuration for a zone.
Requires CF_API_TOKEN env var with:
  - Zone: Zone Settings: Read
  - Zone: DNS: Read
  - Account: Email Routing Addresses: Read
  - Account: Email Routing Rules: Read
"""

import os
import sys
import requests
import json

token = os.environ.get("CF_API_TOKEN")
if not token:
    print("Error: Set CF_API_TOKEN environment variable")
    sys.exit(1)

# aegntic.ai
zone_id = "767d4afbdd2fc685f92052300d4f36f9"
account_id = "548a933e3812ca9cd840b787ca7e1eb1"

headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}

endpoints = [
    (f"/zones/{zone_id}/email/routing", "Email Routing Settings"),
    (f"/zones/{zone_id}/email/routing/dns", "Required DNS Records"),
    (f"/zones/{zone_id}/email/routing/rules", "Routing Rules"),
    (f"/zones/{zone_id}/email/routing/rules/catch_all", "Catch-all Rule"),
    (f"/accounts/{account_id}/email/routing/addresses", "Destination Addresses"),
]

for path, label in endpoints:
    try:
        resp = requests.get(f"https://api.cloudflare.com/client/v4{path}", headers=headers, timeout=10)
        data = resp.json()
        print(f"\n{'='*60}")
        print(f"=== {label} ===")
        print(f"{'='*60}")
        if data.get("success"):
            if "result" in data:
                if isinstance(data["result"], list):
                    for item in data["result"]:
                        if isinstance(item, dict):
                            if "type" in item and item["type"] in ("MX", "TXT"):
                                print(f"  {item['type']} {item['name']} -> {item.get('content', item.get('text', 'N/A'))}")
                            else:
                                print(json.dumps(item, indent=2))
                        else:
                            print(json.dumps(item, indent=2))
                else:
                    print(json.dumps(data["result"], indent=2))
            else:
                print(json.dumps(data, indent=2))
        else:
            print(f"ERROR: {data.get('errors', 'Unknown error')}")
    except Exception as e:
        print(f"EXCEPTION: {e}")

print("\n✓ Done")