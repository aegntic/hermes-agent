---
name: production-safety
description: Preflight destructive infra changes (DNS/IAM/deploy/delete).
---

# Production Safety — Preflight Before Destructive Changes

The pattern that prevents 3am pages. Adapted from a real incident where a
"delete the Worker route" diagnosis severed the only public path to a
production backend. The change was technically correct for the stated
symptom. The change was wrong because the load-bearing role of the thing
being deleted was never identified.

## The reflex

Before any of these actions — and only these — run the preflight:

- Deleting a DNS record, route, worker, or tunnel
- Removing an IAM user, role, key, or OAuth app
- Flipping a deploy to a new region/platform
- Changing a database URL, secret, or environment
- Scaling down to zero, stopping a service, terminating instances
- Disabling a feature flag, toggling a kill switch

The list is short on purpose. If the action is on this list, it is probably
destructive. If it isn't, normal review applies.

## Preflight — name the system before you cut

Spend 60 seconds on this. Cheap. Catches the class of mistake where you
delete the load-bearing thing.

1. **List the components in the request path** that the action will sever.
   Example: `DNS A record @ → 76.76.21.21` severs traffic from apex to the
   current origin. The origin is one component. What's behind it?

2. **For each component about to be cut, ask: what is its load-bearing role?**
   Specifically, in the current architecture:
   - Is the component the ONLY public path to a backend? (Tunnel, CDN,
     single ingress, OAuth redirect)
   - Does a separate deploy platform (Vercel, Fly, Render, etc.) still
     depend on the DNS pointing here, even if it's "old" code?
   - Is the resource referenced by another resource that's still active?
     (Worker → KV namespace, OAuth app → API key, IAM role → running
     service)

3. **If any "yes" is found, stop.** Either:
   - Confirm with the user that the role is no longer needed, OR
   - Find a non-destructive alternative (e.g. add a new record beside the
     old, validate, then remove).

4. **State what you are severing, in plain language, before shipping.**
   Even a one-line "I'm about to delete the @ A record, which will sever
   the only public path to the Fly backend — confirming the backend can be
   retired" is enough to catch the 80% case.

## The lazy version

If preflight feels like ceremony, do this minimum:

- Grep the codebase and config for references to the thing you're about to
  delete. If a single match exists outside the deletion site, treat it as
  load-bearing.
- Open the running system's most recent logs / status. If traffic is
  flowing through the resource, you cannot delete it without a redirect.

## What this skill is NOT for

- Adding new resources (always safe, low cost of rollback)
- Editing code (covered by `verification-before-completion`)
- Backing up before changes (separate concern — `linux-system-troubleshooting`)

## Incident pattern this prevents

The pattern: a user reports a symptom (old build, wrong content, slow
response). You diagnose the symptom at one layer (DNS, IAM, config) and
ship a fix at that layer. The fix is correct for the stated symptom. The
fix breaks an unrelated path that was load-bearing for something the user
didn't tell you about.

The defense: a 60-second trace of the full system. Cheap. Catches the 80%
case. The remaining 20% are surprises no checklist would have caught.

## References

- `references/cloudflare-dns-and-tokens.md` — Cloudflare-specific gotchas
  that interact with this skill: tunnel records are typed `Tunnel` not
  `CNAME`; token shapes (`cfat_`/`cfut_` scoped vs 37-char Global API
  Key with `X-Auth-Email`); `not_before` is enforced on real calls but
  `/tokens/verify` ignores it; record coexistence rules when swapping
  A↔CNAME.
