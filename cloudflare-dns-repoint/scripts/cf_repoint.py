#!/usr/bin/env python3
"""
cf_repoint.py — repoint a zone from one backend to another (scoped-token flow).

POSTs the new A records first and PRINTS the records eligible for deletion.
Does NOT delete by default — operator runs with --delete after verifying
the new origin serves the full route surface (incl. /api/*).

Usage:
  CF_SCOPED_TOKEN=*** python3 cf_repoint.py <zone> /dev/null <new_ip>
  CLOUDFLARE_API_TOKEN=*** python3 cf_repoint.py <zone> ./.env <new_ip> --delete
"""
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request


def load_token(env_path):
    tok = os.environ.get("CF_SCOPED_TOKEN")
    if tok:
        return tok, "env"
    if env_path and os.path.exists(env_path):
        key = os.environ.get("CF_TOKEN_KEY", "CLOUDFLARE_API_TOKEN")
        r = subprocess.run(
            ["bash", "-c", f'source <(grep "^{key}=" {env_path}) && echo "${{{key}}}"'],
            capture_output=True, text=True,
        )
        return r.stdout.strip(), ".env"
    return None, None


def api(method, path, token, body=None):
    url = f"https://api.cloudflare.com/client/v4{path}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}
    if len(args) < 3:
        print("usage: cf_repoint.py <zone> <env_path> <new_ip> [--delete]")
        sys.exit(1)
    zone_name, env_path, new_ip = args[0], args[1], args[2]

    token, src = load_token(env_path)
    if not token:
        print("no token (set CF_SCOPED_TOKEN or pass .env with CLOUDFLARE_API_TOKEN)", file=sys.stderr)
        sys.exit(2)
    print(f"[0] token from {src} ({len(token)} chars)")

    s, d = api("GET", "/user/tokens/verify", token)
    if s != 200 or not d.get("success"):
        print(f"[0] token verify failed: {s} {d}", file=sys.stderr)
        sys.exit(1)
    nb = d["result"].get("not_before", "")
    if nb:
        from datetime import datetime, timezone
        try:
            nb_dt = datetime.fromisoformat(nb.replace("Z", "+00:00"))
            if nb_dt > datetime.now(timezone.utc):
                print(f"[0] token not_before={nb} is in the future — wait or get another token", file=sys.stderr)
                sys.exit(1)
        except ValueError:
            pass
    print(f"[0] token valid")

    s, d = api("GET", f"/zones?name={zone_name}", token)
    if s != 200 or not d.get("success") or not d["result"]:
        print(f"[1] zone lookup failed: {s} {d}", file=sys.stderr)
        sys.exit(1)
    zone_id = d["result"][0]["id"]
    print(f"[1] zone: {d['result'][0]['name']} id={zone_id}")

    for name in (zone_name, f"www.{zone_name}"):
        body = {
            "type": "A",
            "name": "@" if name == zone_name else "www",
            "content": new_ip,
            "proxied": False,
            "ttl": 1,
            "comment": "repoint via cf_repoint.py",
        }
        s, d = api("POST", f"/zones/{zone_id}/dns_records", token, body=body)
        if s == 200 and d.get("success"):
            r = d["result"]
            print(f"[2] POST A {r['name']} -> {r['content']} proxied={r['proxied']}")
        else:
            print(f"[2] POST A {name} failed: {s} {d}", file=sys.stderr)
            sys.exit(1)

    s, d = api("GET", f"/zones/{zone_id}/dns_records?per_page=100", token)
    candidates = []
    for r in d["result"]:
        if r["name"] not in (zone_name, f"www.{zone_name}"):
            continue
        if r["type"] not in ("A", "CNAME"):
            continue
        if r["content"] == new_ip and r["type"] == "A":
            continue
        candidates.append(r)

    print(f"\n[3] {len(candidates)} old record(s) eligible for deletion (operator decision):")
    for r in candidates:
        print(f"    DELETE {r['type']:5s} {r['name']:35s} -> {r['content']} proxied={r.get('proxied')}")

    if "--delete" in flags:
        for r in candidates:
            s, d = api("DELETE", f"/zones/{zone_id}/dns_records/{r['id']}", token)
            if s == 200 and d.get("success"):
                print(f"    DELETED {r['name']} -> {r['content']}")
            else:
                print(f"    FAIL: {s} {d}", file=sys.stderr)
    else:
        print("\n[3] verify new origin serves /, /api/health, and any auth-gated route.")
        print("    then rerun with --delete to remove the old records.")


if __name__ == "__main__":
    main()
