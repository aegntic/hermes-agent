---
name: brand-domain-naming
description: >-
  Pick a domain / brand name for a product or project. Triggers on "find the best
  domain for X", "name this app", "which domain is available", "best option for the
  <project> app". Read the project context FIRST, then get live availability via
  namespace intelligence (Namecheckly / `ae namespace`) — domains AND social handles —
  with domain-intel as a fallback and its false-positive caveats.
---

# Brand / Domain Naming

## Step 0 — read the project before naming it
Understand what the product actually IS before proposing names. A "social-skills app"
can be a coaching product OR a Postiz-clone cross-post desk — the right name is
completely different. Pull the project context first:
- `README.md`, `MEMORY.local.md`, `AGENTS.md` / `CLAUDE.md` in the project root
- grep hardcoded brand strings (`socialskills.app`, `hello@...`, competitor lists) so
  you know the rename blast radius (usually 3–5 spots)
Skip this and you will name the wrong product — the user will be (rightly) annoyed.
This is the single most common failure mode for this task; do not skip it.

## Primary method — namespace intelligence (Namecheckly)
For real availability, check **domains AND social handles** live, not just DNS.
The `ae` CLI ships a `namespace` command backed by Namecheckly, but the installed
`ae` bin is often the stale aedex data-tool build (no `namespace` verb). Two reliable paths:

1. Rebuild + run (if you have the ae-cli repo):
   `cd packages/cli && pnpm build` then `node dist/index.js namespace <name> -t com,ai,io,co,app`
2. Direct endpoint (what actually works from a sandbox) — see `references/namecheckly.md`.
   Returns `{domains:[{domain,available,registerUrl}], socials:[{platform,status,profileUrl}]}`
   plus a deterministic composite score. This is the authoritative signal. Note: the
   installed `ae` bin is often the stale aedex data-tool build with NO `namespace` verb
   (and `pnpm build` rebuilds the whole CLI) — just hit the endpoint directly.
   That file also carries user-facing deep links (from namecheckly.com/llms.txt) for
   routing a human to check a name, plus the full-guide/OpenAPI URLs.

Read the verdict from **domains + socials together**. A name with free `.app`/`.io`/`.ai`
but all socials taken is normal for generic words — claim handles later as `@nameHQ`.
The decisive axis for an *app* is which `.app` is actually free.

## Fallback — domain-intel (passive, DNS/WHOIS only)
Use `research/domain-intel` when you only need DNS/WHOIS/subdomain/SSL signals. Its
`available` command is heuristic and has two false-positive traps:
- WHOIS server unreachable (`.app`/`.dev` → `whois.nic.google` often blocked) reports
  `POSSIBLY AVAILABLE` — a network failure, not availability.
- DNS-empty ≠ available (registered-but-unprovisioned domains return zero records).
Confirm any "available" from domain-intel with a registrar WHOIS (`creation_date` present
= taken) or the Namecheckly endpoint above before trusting it.

## Output
Short ranked table: name · available TLDs · socials free/total · one-line fit note.
Recommend the brand-preserving option when one exists (smallest rename blast radius).
Lazy alt (lite mode): name it in one line, register, swap the hardcoded strings, done.
