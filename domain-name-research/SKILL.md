---
name: domain-name-research
description: "Pick and verify a product domain: authoritative DNS-liveness probe (no creds), registrar pricing when reachable, and the honest limit when web/registry tools are blocked. Use when the user asks to choose a TLD, check availability, or says 'use the domain analyzer'."
trigger: "domain selection, TLD pricing, availability check, 'name domain analyzer', pick a cheap TLD"
---

# Domain Name Research

Class-level skill for choosing + verifying a product domain.

## The reliable probe (no creds, authoritative)
`dig` answers "is this registered?" directly from the nameservers — no API
key, no web tool, no guessing:

```bash
for d in name.xyz name.ninja name.live; do
  a=$(dig +short "$d" 2>/dev/null)
  ns=$(dig +short NS "$d" 2>/dev/null | head -1)
  if [ -z "$a" ] && [ -z "$ns" ]; then echo "$d UNREGISTERED"; else echo "$d taken"; fi
done
```
UNREGISTERED = no A/AAAA **AND** no NS. A parked/expired domain still
has NS → shows "taken" (correct: it's registered, just not serving). This
is the trustworthy signal; treat it as source of truth over any registry JSON.

**Registered-but-parked nuance (verified 2026-07):** a domain can flip from
UNREGISTERED to "taken" between probes within minutes — someone (you, or a
snap-up bot) registered it. Detect the *parked* state specifically:
`dig +short A` returns an IP (e.g. 207.207.210.x parking page) while
`dig +short NS` and `dig +short SOA` are EMPTY. That triple = the name is
registered + pointed at a parking page, not hosted. If your chosen domain
suddenly shows this, it's no longer yours to register — pivot to the next
open candidate (in this session `.ninja` got snapped while `.live`/`.studio`/
`.io` stayed open).

## Pricing — only when reachable
- Porkbun (cheap TLDs) public JSON API used to live at
  `https://porkbun.com/api/json/pricing/all` and `.../availability/<domain>`.
  As of 2026 both return **404** — gated. Don't trust cached paths;
  re-probe, and if 404, read the registrar's static pricing page in a
  browser (not `web_extract`, which may be credit-blocked).
- Web tools (`web_search`, `web_extract`) require Firecrawl credits. With no
  paid Nous Portal credits they return a **billing block**, not a result.
  Don't conclude a domain is taken/unavailable from a web-tool failure.

## Honesty rule (critical)
If registration needs a registrar API key you don't have, or pricing is
unreachable, **say so and refuse to invent a price**. Deliver what you can
prove (DNS liveness + chosen domain wired into config) and name the exact
next step (`add key → register`). Fabricated prices are worse than "unknown".

## Wiring the domain (no code churn)
Most apps read the public base URL from ONE env var
(e.g. `NEXT_PUBLIC_SITE_URL`). Set the canonical domain there; sitemap /
robots / metadata / API-fetch all inherit it. Don't hardcode the domain
across files. Add a `.env.sample` — note `.gitignore`'s `.env*` glob may
block `.env.example`/`.env.sample`; force-add a template that holds ZERO
secrets, or rename to dodge the glob.

## If the user names a skill that doesn't exist
"Use the domain analyzer skill" with no such skill loadable → don't grab the
closest-sounding one (e.g. `website-parts-cloner` is for aesthetic blanks,
NOT domains). Tell the user it's missing and run this probe directly. The gap
is real — this skill should exist.

## Pitfalls
- Assuming a 404 from a registry API = "domain unavailable". It means the
  endpoint moved/gated.
- Treating web-tool billing-block errors as search results.
- Force-adding `.env*` (secrets) to git.
- Hardcoding the domain in many files instead of one env var.

References: `references/domain-dns-probe.md` (ready-to-run script).
