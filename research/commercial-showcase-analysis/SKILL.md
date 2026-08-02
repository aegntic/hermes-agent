---
name: commercial-showcase-analysis
description: "Analyze and document commercial AI showcase projects (THRESHOLD-INC pattern): Android app evolution, agent specs, backend comparisons, validation readiness, and commercial positioning."
category: research
version: 1.0.0
---

# Commercial Showcase Analysis Skill

## When to Use
- Analyzing a commercial AI product showcase (like THRESHOLD-INC/insidher-v1)
- Documenting Android app evolution across versions (v1, admin, studio, etc.)
- Extracting agent specifications (booking agent, receptionist, PA)
- Comparing backend platform decisions (Netlify vs Vercel vs Cloudflare Workers)
- Assessing validation/test readiness for mobile + backend pipelines
- Understanding how showcase projects demonstrate commercial viability

## Core Analysis Framework

### 1. Project Inventory
Scan the showcase root for:
- Multiple app variants (e.g., `insidher-v1`, `admin`, `studio`, `insidher-studio`)
- Specification documents (`*-spec.md`, `*-breakdown.md`)
- Comparison research (`*-comparison.md`, `*-research.md`)
- Validation reports (`*-readiness.md`, `*-validation.md`)
- Master execution prompts (`*-master-prompt.md`)

### 2. Android App Evolution Tracking
For each app variant, document:
- **Package structure**: `com.thresholdinc.insidher` vs `com.thresholdinc.luxe`
- **Target SDK / minSdk / compileSdk** evolution
- **Architecture**: Compose, Hilt/Dagger, WorkManager, SQLCipher/Room
- **Auth model**: ECDSA P-256 device keys, Android Keystore, signed requests
- **Networking**: OkHttp + kotlinx.serialization, backend contract sharing
- **SMS pipeline**: BroadcastReceiver → parser → batch by origin → backend webhook
- **UI screens**: Walkthrough → Onboarding → Thread List → Conversation Detail

### 3. Agent Specification Extraction
From spec docs, capture:
- **Dual-agent model**: Client-facing receptionist + Owner-facing PA (Anita)
- **State machine**: Thread states, valid transitions, terminal states
- **Worker pipeline**: Safety → Memory → Persona → Booking → Timing → Human Gate
- **Validators**: PersonaConsistency, AIDetection, BookingSafety, DepositLogic, HumanGate
- **Inference backend**: OpenRouter free models with fallback chain
- **Non-negotiables**: Client never detects AI, human confirmation gate

### 4. Backend Platform Comparison
Extract decision matrix from comparison docs:
| Criterion | Netlify | Vercel | Cloudflare Workers |
|-----------|---------|--------|-------------------|
| Functions | JS/TS only | Node/Python | JS/TS/Python/Rust/Wasm |
| Queues | Background Functions (15m) | Queues (Beta) | **Queues (GA)** |
| Cron | Scheduled Functions | Cron Jobs (Hobby=daily) | **Cron Triggers (Free)** |
| Kotlin/JVM | No | No | **Kotlin/Wasm (exp)** |
| Pricing | Credit-based | Active CPU | **$5/mo flat + no egress** |
| AU Latency | Lambda (AWS) | Fluid Compute | **330+ PoPs edge** |
| FCM | firebase-admin | firebase-admin | **HTTP v1 API manual** |
| **Winner** | | | **Cloudflare Workers** |

### 5. Validation Readiness Checklist
Verify each surface:
- [ ] Kotlin/Gradle test runner (JUnit 5, 45s build)
- [ ] Cloudflare Workers + Vitest (Hono, 10s test)
- [ ] Android Emulator + ADB SMS (headless boot ~19s, SMS confirmed)
- [ ] Resources: 60GB RAM, 24 cores, 16GB+ available
- [ ] OpenRouter API key configured
- [ ] All Maven dependencies resolved

### 6. Commercial Positioning
Map showcase to business narrative:
- **Product**: Private receptionist + sovereign PA (Insidher)
- **Dual surfaces**: Client sees custom persona; Owner works with Anita
- **Luxury craft**: Obsidian/marble/amber-gold tokens, spring motion
- **Sovereignty**: Encrypted vault, export/delete, on-device optional
- **Monetization**: Tiered subscription + referral credits
- **Platforms**: iOS, Android, Browser — shared core + native shells

## Standard Output Format

When analyzing a showcase, produce:
1. **Executive Summary** (1 paragraph)
2. **Project Inventory Table** (all sub-projects + key files)
3. **Android Evolution Timeline** (version → key changes)
4. **Agent Spec Matrix** (workers, validators, state machine)
5. **Backend Decision Rationale** (winner + caveats + migration path)
6. **Validation Status** (✅/❌ per surface + blockers)
7. **Commercial Viability Assessment** (strengths, gaps, go-to-market readiness)

## Reusable Templates

### Template: Showcase Inventory
```
## [Showcase Name] Inventory
| Sub-project | Type | Key Files | Status |
|-------------|------|-----------|--------|
| insidher-v1 | Android + Workers | ... | Active |
| admin | Android MVP | ... | Early |
| studio | Next.js + ComfyUI | ... | Income-ready |
```

### Template: Backend Comparison
```
## Backend Decision: [Winner]
**Rationale**: [Top 3 reasons]
**Caveats**: [Mitigations for top 3 gaps]
**Migration Path**: [From current → target]
```

### Template: Validation Gate
```
## Validation Gate: [Surface]
- Toolchain: [versions]
- Test command: [exact command]
- Expected time: [seconds]
- Pass criteria: [what "green" means]
- Blocker: [if any]
```

## Scripts

### `scripts/inventory-showcase.sh`
```bash
#!/usr/bin/env bash
# Usage: ./inventory-showcase.sh /path/to/showcase
# Outputs markdown inventory table
```

### `scripts/validate-android.sh`
```bash
#!/usr/bin/env bash
# Validates Android toolchain: SDK, Gradle, emulator, ADB
```

### `scripts/validate-workers.sh`
```bash
#!/usr/bin/env bash
# Validates Workers: wrangler, D1, Queues, Vitest
```

## Linked References
- `references/showcase-analysis-template.md` — Full analysis template
- `references/backend-comparison-criteria.md` — Standard evaluation matrix
- `references/agent-spec-checklist.md` — Required spec sections
- `references/validation-gates.md` — Per-surface validation commands

## Usage Example
```bash
# Analyze THRESHOLD-INC
analyze-showcase /home/ae/AE/02_Showcase/THRESHOLD-INC

# Output: showcase-analysis-THRESHOLD-INC.md
```