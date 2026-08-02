# Domain DNS-liveness probe

Authoritative "is this registered?" check with no creds. Run from a
Linux shell (needs `dig`, usually at `/usr/bin/dig`).

```bash
probe() {
  local d="$1"
  local a ns
  a=$(dig +short +time=3 +tries=1 "$d" 2>/dev/null)
  ns=$(dig +short NS "$d" 2>/dev/null | head -1)
  if [ -z "$a" ] && [ -z "$ns" ]; then
    printf "%-26s UNREGISTERED\n" "$d"
  else
    printf "%-26s taken (has DNS/NS)\n" "$d"
  fi
}
for d in socialskills.ninja socialskills.fun socialskills.xyz \
         socialskills.live socialskills.studio socialskills.app \
         socialskills.dev socialskills.io socialskills.co socialskills.com; do
  probe "$d"
done
```

## Reading the output
| Result | Meaning |
|--------|---------|
| `UNREGISTERED` | No A/AAAA and no NS -> free to register |
| `taken (has DNS/NS)` | Registered (may be parked/expired, but NOT free) |

A parked domain still publishes NS records, so it reads "taken" - that's
correct. The probe cannot distinguish "actively used" from "parked"; both
are registered.

## Sample output (2026-07-24, socialskills candidates)
```
socialskills.ninja     UNREGISTERED
socialskills.fun        taken (has DNS/NS)
socialskills.xyz        taken (has DNS/NS)
socialskills.live       UNREGISTERED
socialskills.studio      UNREGISTERED
socialskills.app        taken (has DNS/NS)
socialskills.dev        taken (has DNS/NS)
socialskills.io         UNREGISTERED
socialskills.co         taken (has DNS/NS)
socialskills.com        taken (has DNS/NS)
```

## When web/registry tools fail
- Porkbun public JSON API (`/api/json/...`) -> 404 as of 2026 (gated).
- `web_search` / `web_extract` -> Firecrawl billing block without paid
  credits. Neither is a real "not found". Fall back to this probe + the
  registrar's static pricing page in a browser.
