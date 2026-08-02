# Insidher Landing Page + Waitlist API

**Session:** 2026-07-11  
**Location:** `/home/ae/AE/02_Showcase/THRESHOLD-INC/luxe-agent/landing/`  
**Stack:** Next.js 14 (App Router), TypeScript, CSS Modules, JSON file DB

---

## Overview

A production-ready landing page for Insidher with a waitlist signup form that saves to a local JSON database. Built to be deployed instantly (Vercel, Netlify, or any Node host).

---

## Stack

| Layer | Choice |
|-------|--------|
| Framework | Next.js 14 (App Router) |
| Language | TypeScript |
| Styling | CSS Modules (no Tailwind — user preference) |
| API | App Router Route Handlers (`/api/waitlist`) |
| Database | JSON file (`landing/data/waitlist.json`) |
| Deployment | `npm run build` → static + dynamic API routes |

---

## Key Files

| File | Purpose |
|------|---------|
| `src/app/page.tsx` | Landing page (client component, `use client`) |
| `src/app/page.module.css` | All styles — obsidian/marble/amber tokens |
| `src/app/api/waitlist/route.ts` | GET (count) / POST (register) |
| `src/lib/db.ts` | JSON file CRUD + duplicate prevention |
| `src/app/globals.css` | Base reset + dark theme |
| `src/app/layout.tsx` | Root layout + metadata + SVG favicon |

---

## API

### GET `/api/waitlist`
```json
{ "count": 42 }
```

### POST `/api/waitlist`
**Request:**
```json
{
  "email": "user@example.com",
  "name": "Jane Doe",
  "phone": "+15551234567",
  "source": "landing"
}
```

**Success (200):**
```json
{ "success": true, "count": 43, "message": "Welcome to the waitlist" }
```

**Duplicate (409):**
```json
{ "success": false, "error": "Email already registered" }
```

**Invalid (400):**
```json
{ "success": false, "error": "Valid email required" }
```

---

## Database

**File:** `landing/data/waitlist.json`

```json
[
  {
    "id": 1720704000123,
    "email": "user@example.com",
    "name": "Test User",
    "phone": "+15551234567",
    "source": "landing",
    "referrer": null,
    "utm_source": null,
    "utm_medium": null,
    "utm_campaign": null,
    "created_at": "2026-07-11T13:20:00.123Z"
  }
]
```

- `id`: timestamp ms (collision-resistant for low volume)
- Email normalized to lowercase on write
- Duplicate check: `list.find(e => e.email === normalizedEmail)`

---

## Landing Page Sections

| Section | Description |
|---------|-------------|
| Hero | "Private Receptionist. Sovereign Assistant." + live waitlist count |
| Stats bar | Waitlist count + "2 Agents" + "3 Platforms" |
| Form | Name (required), Email (required), Phone (optional) |
| Success/Error toast | Inline, color-coded (amber success / coral error) |
| **Demo** | Interactive phone frame showing native SMS flow: client inquiry → Anita draft → deposit request → payment confirmation → vault log |
| Features grid | 6 cards: Custom Receptionist, Anita PA, Native SMS+Deposits, Encrypted Vault, Cross-Platform, Referral Rewards |
| Footer | Privacy / Terms / Contact links |

## Demo Section — Implementation Details

The landing page `src/app/page.tsx` includes an interactive phone frame (`styles.demo`) that shows a complete native SMS conversation flow:

```tsx
<section className={styles.demo}>
  <h2 className={styles.sectionTitle}>See it in action</h2>
  <div className={styles.demoWrapper}>
    <div className={styles.phoneFrame}>
      <div className={styles.phoneHeader}>
        <div className={styles.notch} />
      </div>
      <div className={styles.chatArea}>
        {/* Inbound/outbound messages with timestamps */}
        <div className={`${styles.message} ${styles.inbound}`}>
          <div className={styles.bubble}>Hi, I'm interested in booking a private dinner for two next Friday.</div>
          <span className={styles.time}>10:23 AM</span>
        </div>
        <div className={`${styles.message} ${styles.outbound}`}>
          <span className={styles.time}>10:24 AM</span>
          <div className={`${styles.bubble} ${styles.outgoing}`}>Thank you for reaching out. Anita has checked availability — Friday at 19:30 or 20:00 works. Which do you prefer?</div>
        </div>
        <div className={`${styles.message} ${styles.inbound}`}>
          <div className={styles.bubble}>19:30 is perfect. What's the deposit?</div>
          <span className={styles.time}>10:25 AM</span>
        </div>
        <div className={`${styles.message} ${styles.outbound}`}>
          <span className={styles.time}>10:25 AM</span>
          <div className={`${styles.bubble} ${styles.outgoing} ${styles.deposit}`}>
            <div className={styles.depositHeader}>Deposit Request: $250.00</div>
            <a href="#" className={styles.depositLink}>Secure payment → pay.insidher.app/abc123</a>
            <p className={styles.depositNote}>Reply STOP to opt out</p>
          </div>
        </div>
        <div className={`${styles.message} ${styles.inbound}`}>
          <div className={styles.bubble}>Done. Confirmation received.</div>
          <span className={styles.time}>10:26 AM</span>
        </div>
        <div className={`${styles.message} ${styles.outbound}`}>
          <span className={styles.time}>10:27 AM</span>
          <div className={`${styles.bubble} ${styles.outgoing}`}>Excellent. Deposit confirmed. Friday 19:30 is locked in. See you then.</div>
        </div>
      </div>
      <div className={styles.phoneInput}>
        <input type="text" placeholder="Type a message..." readOnly />
        <button className={styles.sendBtn}>Send</button>
      </div>
    </div>
    <div className={styles.demoLabels}>
      <span className={styles.labelClient}>Client</span>
      <span className={styles.labelYou}>You (via Insidher)</span>
    </div>
  </div>
</section>
```

**CSS** (`page.module.css`) includes:
- Phone frame with notch, rounded corners, shadow
- Message bubbles: inbound (dark), outbound (amber), system (green tint)
- Deposit bubble with secure link + STOP notice
- Fade-in animation on messages
- Scrollable chat area with max-height

This demo visually demonstrates the **native SMS agent** built in the Android app — the same `SmsReceiver`/`SmsSender`/`SmsRepository` pipeline with `EncryptedVault` per-client isolation.

---

## Build & Deploy

```bash
cd /home/ae/AE/02_Showcase/THRESHOLD-INC/luxe-agent/landing
npm install
npm run build   # ✅ passes (tested 2026-07-11)
npm run start   # production server on :3000
```

**Vercel:** Connect repo → auto-detects Next.js → deploys API routes as serverless functions.

---

## Session Notes (2026-07-11)

### CSS Modules over Tailwind
User explicitly prefers CSS Modules. No utility classes. All styling in `page.module.css` with BEM-ish class names.

### Phone-First Form
Form fields: Name → Email → Phone (optional). Matches the app's phone-first auth pattern.

### JSON File DB
No external DB needed for MVP waitlist. JSON file survives deployments on persistent disk (Vercel `/tmp` is ephemeral — for production use Neon, Supabase, or PlanetScale). Documented in code comments.

### Duplicate Prevention
Email normalized to lowercase + trimmed. `409 Conflict` on duplicate with clear message.

### Build Issue: CSS Import in Client Component
Next.js 14 + CSS Modules in a `"use client"` component needs the CSS file to be imported directly in the component file (which `import styles from './page.module.css'` does). Works out of the box.

---

## Commands

```bash
# Dev
cd landing && npm run dev          # http://localhost:3000

# Build
npm run build                      # type-check + compile

# Test API
curl http://localhost:3000/api/waitlist
curl -X POST http://localhost:3000/api/waitlist \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","name":"Test","phone":"+15551234567"}'
```