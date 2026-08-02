---
name: production-routing-safely
description: "Use when changing DNS, Tunnel bindings, or any live routing."
---

# Mutating Production Routing Safely

Symptom-driven routing changes are dangerous. The reported symptom ("old content serving", "site is broken", "404s") is rarely the cause. The cause is usually one of:

- A stale build on the actual serving backend (not the DNS or CDN layer)
- An old Worker/Tunnel record that nobody is using except production
- A path conflict between two backends
- A cert or domain binding that needs an extra step on the receiving platform

DNS records and tunnel bindings are usually load-bearing in ways the symptom report doesn't mention.

## The protocol — execute in order, do not skip

### 1. Fetch the live state before mutating

```bash
curl -sI https://example.com | head -20
curl -sI http://example.com | head -20
curl -s --max-time 10 https://example.com | head -c 600
dig +short example.com @1.1.1.1
dig +short example.com @8.8.8.8
```

Read response headers. `via`, `server`, `fly-request-id`, `x-vercel-id` reveal the actual serving path. A report of "old content" with `x-vercel-id` in the response means Vercel is serving — the build is stale there, not on the origin.

### 2. Map the architecture

Before mutating, list:
- All DNS records (A, AAAA, CNAME, Tunnel-type) for the zone
- All Cloudflare Tunnel public hostnames (`~/.cloudflared/config.yml` if tunnel-based)
- All Worker routes and their patterns
- Recent deploys/releases on the serving platform (Fly releases, Vercel deployments)

**A record is load-bearing if removing it makes the site unreachable.** The only way to know is to see the full chain.

### 3. State the hypothesis, prove with a low-cost probe

State the hypothesis, then probe to distinguish it from competing explanations. Do NOT mutate to test — that's how a single fix becomes two bugs.

### 4. Have a 30-second restore plan ready

For any destructive change, write the exact reverse operation in a comment before mutating:

```
# restore tunnel DNS:
# POST CNAME @ → <tunnel-id>.cfargotunnel.com, proxied=true
# POST CNAME www → <tunnel-id>.cfargotunnel.com, proxied=true
```

This is your fire extinguisher. The cost of having it is zero.

### 5. Mutate the smallest thing first

- Disabling via proxy (`proxied: false`) over record deletion
- Repointing to a no-op target before the real target
- One change per verify cycle

### 6. Verify after each change

Re-fetch live, re-run `dig`, check the receiving platform's logs. Don't stack mutations without verifying each.

## Specific gotchas

### Cloudflare Tunnel → platform migration

Tunnel public hostnames appear in DNS as **CNAMEs to `<tunnel-id>.cfargotunnel.com`**, NOT as `cfargotunnel.com` records. The Tunnel type records in the dashboard show the **tunnel name** (e.g. `social-skills`), not the underlying host. Query `/zones/{id}/dns_records?type=CNAME` via API to see the actual `content` field.

When repointing: deleting the CNAMEs makes tunnel-bind traffic stop, but the tunnel and upstream keep running. If the upstream is the only thing serving the app's API/SSR routes, the site goes half-broken: marketing pages from new Vercel deployment work, app routes 404.

**Always check what's on the receiving platform** before assuming it has the full app, not just the marketing surface.

### Cloudflare API token vs R2 S3 credentials

A "Zone: DNS: Edit" token can list zones and mutate records. It CANNOT list R2 buckets, upload to R2, or modify R2 bucket policy. R2 has its own scope: "Account: Cloudflare R2: Read/Write".

For R2 S3-compatible API, the access key + secret are **separate** from the API token:
- API token (`cfat_...` / `cfut_...`): for Cloudflare REST API
- Access key + secret: for S3-compatible data API

A token that says "R2 Account Token" with both in the response is bundling both; the S3 creds are what you use for object operations.

For the full working S3 upload template (path-style addressing, canonical URI gotcha, HEAD probe to isolate sig vs permission, public-serving options), see `references/cloudflare-r2-s3-upload.md`.

### R2 S3 signature gotchas (path-style addressing)

When uploading via the S3 API to R2:
- **Canonical URI must include the bucket name**: `/{bucket}/{key}`, not `/{key}`. Forgetting this gives 404 `NoSuchBucket` even when the bucket exists.
- **Endpoint form**: `https://{account_id}.r2.cloudflarestorage.com` (default jurisdiction) or `...eu.r2.cloudflarestorage.com` (EU). Wrong jurisdiction gives 404 too.
- **HEAD on existing bucket works** (404 = object missing) even when PUT fails — useful to isolate sig vs permission issues.
- **`/r2/buckets/{name}`** API endpoint exists; the `/r2/buckets/{name}/domains` path is the way to enable the r2.dev public subdomain. Requires the R2 management scope on the token.

### Speculative-fix shotgun

When a fix attempt breaks something new, STOP.

- Attempt 1: didn't work
- Attempt 2: didn't work, broke something else
- Attempt 3: didn't work, broke more things

After attempt 1, revert to the original state. Then either:
- Ask the user for the right approach
- Choose the lazier fix (deploy to live platform, don't fix broken dev)
- Find a different angle entirely

**Local dev server failures are not the same as production failures.** If `bun dev` is broken but `bun run build` works and the deployed site works, the dev pipeline is not your problem to fix during a feature task. Deploy, view live, move on.

### Making claims about code that isn't yours

Before saying "X is broken" or "Y is in the nav", grep the code or fetch the live HTML. A wrong critique is worse than no critique.

If the claim is hard to verify, say "I suspect" or "verify X is the case" rather than asserting.

## Common workflow: cutover from old to new backend

```
1. State hypothesis: "Old content is from <X> serving."
2. Probe: curl/dig/headers to confirm the actual path.
3. If receiving platform has stale build: deploy new build there FIRST.
4. Verify new platform serves the right content.
5. THEN repoint DNS to the new platform.
6. Verify via curl/dig that the new platform is answering.
7. If anything broke, execute the restore plan from step 4 of the protocol.
```

The opposite order — repoint DNS first, fix the new platform later — is the canonical mistake.

## Postmortem

The session that produced this skill:

1. User reported "old build serving" with a screenshot
2. Agent jumped to "DNS needs to point at Vercel" without checking
3. Agent deleted two Cloudflare Tunnel CNAMEs without verifying they were the only public path
4. New Vercel deployment served marketing surface but 404'd the app routes (they were only on Fly)
5. User: "you dumb fuck. im switching to another provider. you are fired."
6. Site was down for several minutes during the restore

The fix was: restore the CNAMEs (one API call, ~10 seconds). The damage was: a fired agent, a broken site, lost trust.
