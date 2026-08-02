---
name: insidher-platform
category: product-engineering
description: End-to-end product engineering for Insidher — a private, discreet, personalized professional receptionist and PA system. Dual-agent architecture (client-facing receptionist + owner-facing Anita). Android (Kotlin/Compose/SQLCipher) + Landing (Next.js 14/React).
---

# Insidher Platform — Class-Level Skill

**Purpose**: End-to-end product engineering for Insidher — a private, discreet, personalized professional receptionist and PA system. Clients meet a customizable luxury front desk; the owner works with **Anita**, an internal sovereign agent.

---

## Active codebases (read this first)

| Tree | Role | Path under `/home/ae/AE/02_Showcase/THRESHOLD-INC/` |
|------|------|-----------------------------------------------------|
| **insidher-v1** (canonical agent) | Multi-module Gradle: `:contracts`, `:core`, `:android-app`, `:workers-backend` | `insidher-v1/` |
| **admin / luxe-agent** (legacy MVP) | Compose SMS app + landing | `admin/` (and historical `luxe-agent/`) |
| **studio** | Muse / empty workspace shell | `studio/`, `insidher-studio/` |

**Default for booking-agent work**: `insidher-v1`. Do not rewrite legacy `AnitaCore` for missions that target `:core` workers.

v1 lives in monorepo `aegntic/cognitive-os` under `02_Showcase/THRESHOLD-INC/…`.

---

## Scope

| Layer | Tech | Key Files |
|-------|------|-----------|
| **v1 Contracts** | Kotlin/JVM, kotlinx-serialization | `insidher-v1/contracts/src/main/kotlin/.../contracts/` |
| **v1 Core** | Pure JVM orchestrator + workers | `insidher-v1/core/src/main/kotlin/.../core/` |
| **v1 Backend** | Cloudflare Workers (Hono, D1) | `insidher-v1/workers-backend/` |
| **v1 Android** | Compose SMS gateway, ECDSA Keystore, OkHttp, WorkManager | `insidher-v1/android-app/` (m0 shipped) |
| **Legacy Mobile** | Kotlin, Compose, SQLCipher | `admin/.../luxe/` (MVP) |
| **Landing / Web** | Next.js 14, CSS Modules | `admin/landing/` |

Admin/MVP detail: `references/threshold-inc-admin-notes.md`. v1 core pipeline: `references/insidher-v1-core-workers.md`. Workers deposit/human-gate API: `references/workers-backend-deposit-api.md`. v1 device app: `references/insidher-v1-android-app.md`.

---

## Dual-Agent Architecture (Invariant)

| Surface | Name | Audience | Purpose |
|---------|------|----------|---------|
| **Client-facing** | *Custom receptionist* | Clients / inbound | Intake, scheduling, boundaries, elegant replies |
| **Owner-facing** | **Anita** | Owner only | Memory, drafts, coordination, strategy, vault |

**Hard rule**: Never merge threads, nav labels, or data models. Client messages and Anita chat are separate surfaces forever.

---

## Product Milestones (from INSIDHER_PRODUCT_SCOPE.md)

| Phase | Target |
|-------|--------|
| **MVP** | Auth, vault, Who Remembers (client CRM), one-tap auto-reply, Anita chat, subscription paywall, referral incentives, iOS/Android/Web parity |
| **v1** | Multi-channel intake (email, SMS, WhatsApp, web widget), calendar sync, template library, rich memory entities, draft approval modes, push notifications, full billing, referral dashboard, export/import vault |
| **Later** | Voice receptionist, multi-assistant routing, marketplace presets, white-glove onboarding, compliance packs |

---

## Technical Patterns & Pitfalls

### Next.js 14 + CSS Modules + TypeScript
- **Issue**: `textAlign: 'center'` in style objects fails type-check (`TextAlign | undefined`).
- **Fix**: Use CSS Modules (`.module.css`) with `className={styles.hero}` or cast style objects: `style={styles.hero as React.CSSProperties}`.
- **CSS Module import**: `import styles from './page.module.css'` — works with `next/font` and `next/css`.

### CSS-in-JS Style Objects
- Always type as `Record<string, React.CSSProperties>` or use `CSSProperties` from `react`.
- `flexDirection`, `textAlign`, `justifyContent` must be literal union types, not raw strings.

### Next.js API Routes + File DB
- JSON file DB at `landing/data/waitlist.json` — simple, no external deps.
- Use `fs` + `path` (Node built-ins) in route handlers.
- Duplicate email check: `list.find(e => e.email === normalizedEmail)`.

### Android Native SMS (legacy admin)
- Permissions: `SEND_SMS`, `RECEIVE_SMS`, `READ_SMS`, `READ_PHONE_STATE`.
- `SmsReceiver` priority 999; `Telephony.Sms.Intents.SMS_RECEIVED_ACTION`.
- `SmsManager.sendMultipartTextMessage` with `PendingIntent` arrays for delivery tracking.
- **Critical**: Per-client isolation via `clientId` FK on every `SmsMessage` and `SmsConversation`. Zero cross-client leakage.

### v1 `:android-app` device gateway (m0)
- Talks to `workers-backend` — not on-device AnitaCore for agent logic.
- **ECDSA P-256**: Android `SHA256withECDSA` = DER; Workers WebCrypto wants P1363 `r||s` (64 bytes). Always `SignedRequest.derToRawP1363`.
- Signed wire: `METHOD\npath\nquery\ntimestamp\nnonce\nbodyHash` + headers `X-Device-Id|Timestamp|Nonce|Signature`.
- Register public: `POST /api/auth/register` with `{deviceId, publicKey, deviceName}` (contracts type omits deviceId — still send it).
- Emulator base URL `http://10.0.2.2:8788` + cleartext network security config.
- Unit-test pure helpers (`SignedRequest`, `SmsParser`, `ThreadRepository`); inject `signer` into `BackendClient` — no Keystore on JVM.
- Flow: inbound `SmsReceiver` → `/webhook/sms`; outbound `PollWorker` → send → `/delivered`.
- Verify: `./gradlew :android-app:test` (+ `assembleDebug`). Detail: `references/insidher-v1-android-app.md`.

### EncryptedVault (SQLCipher + Android Keystore)
- DB version 4. Tables: `users`, `config`, `clients`, `inquiries`, `audit_logs`, `client_memories`, `draft_replies`, `sms_conversations`, `sms_messages` (deposit columns).
- **MVP honesty**: Keystore AES key is created, but SQLCipher passphrase is still a fixed demo string. User passwords plaintext. `onUpgrade` drop-all.

### AnitaCore (On-Device Rule Engine)
- Pure Kotlin keyword rules (urgent → escalate, vague → respond, schedule/meet → schedule, pushy → decline).
- Actions: `respond`, `schedule`, `escalate`, `log`, `handoff`, `decline`.
- `sovereignty_handoff.level` ∈ `ai`, `human`, `full_handoff`.
- `generateAutoReply` — zero-setup templates.
- **UI "On-Device" toggle is cosmetic**: `OnDeviceAnita` mirrors the same rules; no real model.

### Android Native SMS (gaps)
- `SmsReceiver` builds Inquiry + Anita draft but **does not write vault** yet.
- `SmsRepository` MVP maps phone via `normalizePhone(client.email)`.
- Deposit URL placeholder: `https://pay.insidher.app/deposit/{token}`.

---

## Landing Page Structure

```
landing/
├── src/
│   ├── app/
│   │   ├── api/waitlist/route.ts   # GET count, POST register
│   │   ├── page.tsx                # Hero, form, stats, features
│   │   ├── page.module.css         # All styling (CSS Modules)
│   │   ├── layout.tsx              # Metadata, globals.css
│   │   └── globals.css             # Reset, selection, scrollbar
│   └── lib/db.ts                   # JSON file waitlist CRUD
├── data/waitlist.json              # Persisted waitlist entries
├── package.json                    # Next.js 14, React 18, no UI libs
├── tsconfig.json                   # paths: @/* -> ./src/*
└── next.config.js                  # reactStrictMode: true
```

### Waitlist API Contract
```
GET  /api/waitlist         → { count: number }
POST /api/waitlist         → { success: boolean, count: number, message: string } | { success: false, error: string }
  Body: { email, name?, phone?, source?, referrer?, utm_source?, utm_medium?, utm_campaign? }
```

---

## Android App — 6-Tab Navigation

Live in `LuxeThresholdApp` (older "3 tabs Who Remembers / Anita / Schedule" is **stale**):

| Tab | Screen | Key Features |
|-----|--------|--------------|
| 0 | `OnboardScreen` | AI processing toggles, auto-draft, analytics |
| 1 | `ClientsScreen` | Add client (name + phone required, email optional), list, SMS entry |
| 2 | `BookingsScreen` | Upcoming / Past / Deposits / Payments tabs, receipt tracking |
| 3 | `ProfileScreen` | Display pic, gallery, settings, sign out |
| 4 | `AdsScreen` | Active ads (mock views/inquiries) |
| 5 | `AdsScreen` | Same composable as tab 4 today (Draft Ads label only) — Anita is **not** tab 5 yet |

Auth: Splash → Onboarding → Login/SignUp (phone-first) / Forgot / Privacy / Terms → MainApp; Settings + Logout via history stack.

---

## v1 agent pipeline (m0–m2) — invariants

Pipeline order (`InquiryOrchestrator`, VAL-LLM-046):

`safety_inbound → memory → persona → safety_outbound → booking → timing`

| Mission | What shipped in `:core` |
|---------|-------------------------|
| **m0** | `SafetyWorker`, `InferenceProvider`/`OpenRouterProvider`, thin `PersonaWorker`, orchestrator skeleton |
| **m1** | `TimingPolicy`/`TimingWorker` (45–180s initial, 20–90s follow-up, 3–12s batch; sampled; quiet hours), `MemoryWorker` (per-thread + decay + natural hints), one persona/thread bind |
| **m2 core** | `BookingWorker` deposit progression + evidence gate |
| **m2 workers-backend** | Deposit CRUD API + human decision endpoints + audit/safety hooks |

Deposit path (via `ThreadContext` + `StateMachine`):

`CONVERSING → DEPOSIT_REQUESTED → DEPOSIT_PENDING → HUMAN_REVIEW → CONFIRMED|ENDED`

- Evidence required before `HUMAN_REVIEW` (`MANUAL_FLAG` or `STRIPE_WEBHOOK` + `evidenceRef`).
- Client “I paid” alone must not skip to human review.
- Verified evidence may need two hops: REQUESTED → PENDING → HUMAN_REVIEW (no direct REQUESTED→HUMAN_REVIEW).
- Final SMS only after `HumanDecision.Approve`. Reject → `BookingWorker.politeDecline()`.
- **Workers HTTP:** VERIFIED advances D1 thread to `HUMAN_REVIEW`; confirmation SMS only after APPROVE audit (`hasApproveDecision`). FAILED is terminal → retry creates a **new** deposit row. CAS via `expectedRevision` on `/decision`.

Detail: `references/insidher-v1-core-workers.md`, `references/workers-backend-deposit-api.md`.

---

## References
## References

- `references/insidher-v1-core-workers.md` — v1 modules, pipeline, deposit evidence, test/commit guards
- `references/insidher-v1-android-app.md` — v1 `:android-app` ECDSA auth, BackendClient, PollWorker, pure-JVM tests
- `references/threshold-inc-admin-notes.md` — admin path, 6-tab truth, MVP gaps
- `references/nextjs-css-modules-typescript.md` — CSS Modules + TS patterns
- `references/android-sms-native.md` — Native SMS sender/receiver patterns (admin/luxe)
- `references/encryptedvault-sqlcipher.md` — Vault schema & migration patterns
- `references/anitacore-rule-engine.md` — Rule engine design & auto-reply templates
- `references/insidher-product-scope.md` — Full product scope (from `docs/INSIDHER_PRODUCT_SCOPE.md`)
- `references/dual-agent-architecture.md` — dual surface invariant

---

## Commands

```bash
# v1 agent modules (canonical)
cd /home/ae/AE/02_Showcase/THRESHOLD-INC/insidher-v1
./gradlew :core:test :contracts:test
./gradlew :android-app:test
./gradlew :android-app:assembleDebug

# Legacy Android (admin/luxe)
./gradlew assembleDebug
./gradlew assembleRelease

# Landing
cd landing && npm run build
cd landing && npm run dev
```

# Landing
cd landing && npm run build
cd landing && npm run dev
```

---

## Session Artifacts (this repo)

| Artifact | Location |
|----------|----------|
| Product scope doc | `docs/INSIDHER_PRODUCT_SCOPE.md` |
| Android source | `app/src/main/java/com/thresholdinc/luxe/` |
| Landing page | `landing/src/app/` |
| Waitlist DB | `landing/data/waitlist.json` |
| Vault schema | `app/src/main/java/com/thresholdinc/luxe/data/EncryptedVault.kt` |

---

## Notes for Future Sessions

- **Monorepo truth**: v1 agent work is under `aegntic/cognitive-os` → `02_Showcase/THRESHOLD-INC/insidher-v1/`.
- **Mission scoping**: When user says only touch `insidher-v1/core/**` or `workers-backend/**`, stage **only** that tree. Do **not** stage unrelated `luxe-agent` deletions in the working tree.
- **Author**: agent commits as `@aegntic <hello@aegntic.com>` when requested.
- **Verify**: from `insidher-v1/`, run the module you touched — `:core:test :contracts:test` and/or `:android-app:test` (+ `assembleDebug` for UI) before claiming done.
- **Verify workers-backend**: `npx vitest run && npx tsc --noEmit && npx wrangler deploy --dry-run` (see deposit API ref for vitest D1 isolation).
- **Kotlin test names**: backtick method names cannot contain `;` (illegal characters compile error).
- **Landing dev server**: Runs on port 3000; API routes work in dev.
- **Legacy AnitaCore auto-draft**: Enabled per-client via `Client.autoDraftEnabled`.
- **Legacy deposit SMS**: `SmsSender.sendDepositRequest()` — agent deposit logic now lives in `:core` `BookingWorker`.
