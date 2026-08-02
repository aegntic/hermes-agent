# First-run pulse when no analytics/tracing/payments are wired

Observed running `ce-product-pulse` on a fresh Next.js app (Social Skills)
with zero external instrumentation. The skill assumes PostHog/Sentry/Stripe;
this captures the fallback that actually worked.

## Situation
- No `STRATEGY.md`, no `.compound-engineering/config.local.yaml` → skill treats
  as first run.
- Only real data source: the app's local persistence (here `data/db.json`:
  users, sessions, posts, accounts, media).
- External analytics/tracing/payments → "no data" until connected.

## What to do (the working pattern)
1. Phase 0 config check: confirm `__NO_CONFIG__`. Read the local store
   read-only.
2. Seed `pulse_*` config in `.compound-engineering/config.local.yaml` with the
   events you CAN measure from the store (e.g. `compose_submit`,
   `publish_success`) and set `pulse_pending_metrics` for the rest
   (activation_rate, WAU, MRR).
3. Run the window math: 24h with a **15-min trailing buffer**
   (`[now-24h-15m, now-15m]`) — same as the skill specifies.
4. Tally from the store: users, sessions, posts in window, per-platform publish
   success/fail, distinct accounts targeted.
5. Report honestly: headline "loop is alive / pre-traffic", show the numbers,
   label external sources as no-data. Don't fake activation or revenue.
6. Write report to `docs/pulse-reports/YYYY-MM-DD_HH-MM.md`.

## Gotchas
- `git rev-parse --show-toplevel` for a subfolder project returns the PARENT;
  write config + reports relative to that root, not cwd.
- No PII in the saved report (no emails/account IDs) — the skill enforces this.
- AskUserQuestion isn't available under Hermes; surface config choices as a
  numbered chat list and let the user correct. See `ce-hermes-native` SKILL.md.

## One-round edit offer
After seeding config, show it and offer edits rather than block — but don't
loop. If the user stays silent, the seeded config stands for future pulses.
