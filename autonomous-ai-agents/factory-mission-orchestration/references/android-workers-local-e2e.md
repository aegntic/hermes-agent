# Android + Cloudflare Workers local e2e (user-path)

Use after mission features ship and the user wants a real device/emulator walkthrough.

## Stack order

1. Workers local: `npx wrangler dev --port 8788 --ip 0.0.0.0 --local` from `workers-backend/`
2. Secrets: `.dev.vars` with `OPENROUTER_API_KEY=sk-or-…` (not a random `v1-…` token — models list can 200 while chat completions 401)
3. Emulator: AVD already named in mission `services.yaml` (e.g. `luxe-preview`); headed if `DISPLAY` set
4. Install debug APK; grant runtime SMS perms only (`INTERNET` is not grantable)

## D1 schema pitfall (HTTP path)

If `ensureSchema` runs only in `queue` / `scheduled` handlers, first `POST /webhook/sms` hits empty D1 → generic 500.

```ts
// default export fetch:
async fetch(req, env, ctx) {
  await ensureSchema(env.DB)
  return app.fetch(req, env, ctx)
}
```

Signal: sqlite under `.wrangler/state/v3/d1/.../*.sqlite` has no tables while health 200s.

## OpenRouter free models

- `sk-or-…` required for chat
- Named free models often **429** upstream; `openrouter/free` is a durable local default
- `models` GET 200 does not prove chat works — smoke one completion before blaming the queue

## First-install UX (walkthrough → name → app)

Preferred cold-start order for consumer Android agents:

1. **Walkthrough** (3 short pages + skip) — product promise
2. **Demo page** — static fake SMS bubbles + disabled Approve/Reject/Escalate strip (no real SMS)
3. **Streamlined onboarding** — **name only**; bake tone/vocab/offerings/deposit/boundaries as defaults in code when calling `createPersona`
4. Threads list

Prefs: `walkthroughDone` then `onboarded`. Do not dump 6 form fields on first install.

```
startDestination =
  !walkthroughDone → walkthrough
  !onboarded → onboarding (name + Start)
  else → threads
```

## Android UI automation (Compose)

```bash
adb shell uiautomator dump /sdcard/ui.xml
# parse text="Next"|"Start"|"Set your name" … bounds="[x1,y1][x2,y2]" → tap midpoints
# long forms only: adb shell input swipe 540 1500 540 400 200
adb emu sms send +61412345678 "hey free thursday?"
```

Refresh icon often `content-desc="Refresh"`. HUMAN_REVIEW shows Approve / Reject / Escalate.
Dismiss IME (`KEYCODE_BACK`) before tapping bottom primary buttons.

## Outbound SMS delivery

- Backend enqueues `outbound_sms` with `deviceId`
- App PollWorker must poll that device; **pm clear / reinstall rotates deviceId** → old rows stuck undelivered (not a send bug)
- Periodic-only poll (15m) is too slow for e2e — enqueue a **one-shot** WorkManager job on app start, keep periodic for later

## Approval gate without full deposit UI

If deposit API insert is awkward mid-test, SQL can force `threads.state=HUMAN_REVIEW` for Approve UI only. Prefer real `POST …/deposits` + evidence when API schema is ready.

## Minimal success criteria

| Check | Pass |
|-------|------|
| Onboarding creates persona + device_keys row | yes |
| SMS → messages inbound | yes |
| LLM produces outbound message row | yes |
| Thread appears in list after refresh | yes |
| Approve → CONFIRMED + human_gate confirmation body | yes |

## Related

Mission takeover/swarms: parent skill + `parallel-mission-e2e-swarms.md`.
