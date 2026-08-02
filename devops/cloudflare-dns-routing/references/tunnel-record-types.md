# Tunnel record types in the Cloudflare dashboard

Cloudflare Tunnels show up in the DNS UI as records of type **`Tunnel`**, not `CNAME`. The dashboard hides the underlying `*.cfargotunnel.com` host and shows the friendly tunnel name instead. This is the single biggest source of "I deleted the wrong record" mistakes.

## What the dashboard shows

```
DNS records for example.com
┌────────────────────┬────────┬──────────────────┬─────────┬───────┐
│ Name               │ Type   │ Content          │ Proxy   │ TTL   │
├────────────────────┼────────┼──────────────────┼─────────┼───────┤
│ example.com        │ Tunnel │ my-tunnel-name   │ Proxied │ Auto  │
│ www.example.com    │ Tunnel │ my-tunnel-name   │ Proxied │ Auto  │
└────────────────────┴────────┴──────────────────┴─────────┴───────┘
```

**What's actually happening in DNS:** the record is a CNAME to `<tunnel-uuid>.cfargotunnel.com`. The dashboard just renders it as a `Tunnel` typed row for ergonomics.

## The wrong way to find these via API

```python
# WRONG — returns nothing, the API filters on the wire type which is CNAME,
# but the dashboard-facing type is "Tunnel" and the API uses a different namespace.
status, data = api("GET", f"/zones/{zone_id}/dns_records?type=CNAME")
```

The Cloudflare API has a separate concept of `type` (the wire DNS type) vs the dashboard's "Tunnel" rendering. The records **are** CNAMEs on the wire. So `?type=CNAME` should work — but in some accounts/dashboards the type field comes back as `"Tunnel"`, not `"CNAME"`. This depends on whether the tunnel was created via the dashboard or via `cloudflared tunnel route dns`.

## The right way

Query with no `type` filter and inspect the `type` field on each record:

```python
status, data = api("GET", f"/zones/{zone_id}/dns_records?per_page=100")
for r in data["result"]:
    if "cfargotunnel.com" in r.get("content", "") or r.get("type") == "Tunnel":
        # this is a tunnel binding
        tunnel_records.append(r)
```

Or use the `cloudflared` CLI to list tunnel routes — it queries the same data through a different path:

```bash
cloudflared tunnel route ip list
cloudflared tunnel route dns list
```

## Why the dashboard shows the friendly name

When you create a tunnel binding via the dashboard, you pick the tunnel by its friendly name (the one shown in the Zero Trust dashboard). Cloudflare stores the binding as a CNAME to the tunnel's UUID.cfargotunnel.com internally, but renders the user-facing "Content" as the friendly name. Both views are the same record.

## Deleting a tunnel binding

You can delete a tunnel binding from either side:

1. **DNS UI** — works but the tunnel itself still exists in Zero Trust. The tunnel is still running, just not reachable from this domain.
2. **Zero Trust → Networks → Tunnels → <tunnel> → Public Hostname tab** — removes the public-hostname binding. Cloudflare then auto-removes the DNS record.
3. **`cloudflared tunnel route dns delete <tunnel> <hostname>`** — CLI form of (2).

If you only do (1), the tunnel keeps running and the binding reappears if the tunnel config in `~/.cloudflared/config.yml` still lists that hostname. Read the config first.

## What the user sees (and what they don't)

User-visible: "Tunnel" type, friendly content, orange cloud, edit/delete buttons.

User-invisible: the actual CNAME target (`<uuid>.cfargotunnel.com`), the tunnel UUID, the connection status, which `cloudflared` instances are currently connected.

If the connection is down (cloudflared not running), the tunnel record still exists in DNS and still proxies — but the origin returns 502/504 with `cf-ray: ...` headers. The user thinks "Cloudflare is broken" when it's actually their tunnel daemon.
