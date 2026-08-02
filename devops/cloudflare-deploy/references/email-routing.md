# Cloudflare Email Routing API — Permissions & Usage

## Critical Permission Requirement

The `/zones/{zone_id}/email/routing` endpoint (and related DNS/rules endpoints) requires **Zone → Zone Settings → Read** permission — NOT the Email Routing-specific permissions.

This is a common gotcha: the endpoint path is `/email/routing` but the auth check is for generic **Zone Settings**.

### Required API Token Permissions

| Category | Permission | Scope |
|----------|------------|-------|
| **Zone** | **Zone Settings → Read** | **REQUIRED for /email/routing settings endpoint** |
| Zone | DNS → Read | For checking MX/TXT records |
| Account | Email Routing Addresses → Read | For destination address list |
| Account | Email Routing Rules → Read | For routing rules list |

### Wrangler OAuth Token Limitation

The `wrangler login` OAuth token (`cfoat_...`) does **not** include Zone Settings → Read. It has `zone:read` scope but that's different from the API token permission "Zone Settings: Read".

**Solution**: Create a dedicated API Token at https://dash.cloudflare.com/profile/api-tokens with the permissions above.

---

## API Endpoints Reference

Base: `https://api.cloudflare.com/client/v4/`

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/zones/{zone_id}/email/routing` | GET | Email routing settings (enable/disable status) |
| `/zones/{zone_id}/email/routing/dns` | GET | Required DNS records (MX, SPF, DKIM) |
| `/zones/{zone_id}/email/routing/rules` | GET | List routing rules |
| `/zones/{zone_id}/email/routing/rules/catch_all` | GET | Catch-all rule |
| `/accounts/{account_id}/email/routing/addresses` | GET | Verified destination addresses |

---

## Common Email Routing Issues Checklist

When emails aren't arriving:

1. **Destination address not verified** — Cloudflare sends verification email; must click link
2. **MX records missing** — Need `mx.cloudflare.net` records at zone apex
3. **SPF/DKIM not configured** — TXT records for `_cloudflare-email` and `v=spf1 include:_spf.mx.cloudflare.net ~all`
4. **No routing rules** — Must create rule: `*` → your Gmail address
5. **Catch-all disabled** — Enable if you want all `@domain` forwarded
6. **Gmail spam/junk** — Check spam folder; forwarded emails often land there

---

## Quick Test Script

```bash
export CF_API_TOKEN="your...f9"  # aegntic.ai
account_id="548a933e3812ca9cd840b787ca7e1eb1"

python3 <<'PY'
import os, requests, json
h = {"Authorization": f"Bearer {os.environ['CF_API_TOKEN']}", "Content-Type": "application/json"}
for path, label in [
    (f"/zones/{zone_id}/email/routing", "Settings"),
    (f"/zones/{zone_id}/email/routing/dns", "DNS Records"),
    (f"/zones/{zone_id}/email/routing/rules", "Rules"),
    (f"/accounts/{account_id}/email/routing/addresses", "Addresses"),
    (f"/zones/{zone_id}/email/routing/rules/catch_all", "Catch-all"),
]:
    r = requests.get(f"https://api.cloudflare.com/client/v4{path}", headers=h)
    print(f"\n=== {label} ===")
    print(json.dumps(r.json(), indent=2))
PY
```

---

## Source

- Cloudflare Community: [What permissions do I need for email routing settings api?](https://community.cloudflare.com/t/what-permissions-do-i-need-for-email-routing-settings-api/579667)
- Confirmed by MVP Chaika (Nov 2023)