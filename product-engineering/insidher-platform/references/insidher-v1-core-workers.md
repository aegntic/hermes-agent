# Insidher v1 — `:core` workers & orchestrator

## Layout

```
insidher-v1/
├── contracts/     # shared types + StateMachine (JVM)
├── core/          # InquiryOrchestrator + workers + safety + inference
├── android-app/   # device SMS gateway + Compose (m0; see references/insidher-v1-android-app.md)
└── workers-backend/  # Cloudflare Workers (do not touch unless mission says so)
```

Run tests from `insidher-v1/`:

```bash
./gradlew :core:test :contracts:test
./gradlew :android-app:test   # when touching android-app
```

## Pipeline (do not reorder)

1. Terminal / HUMAN_REVIEW gate  
2. `safety_inbound`  
3. Quiet hours hold (AvailabilityPolicy) — no SMS  
4. `memory` — `MemoryWorker.observe` + `naturalHints`  
5. `persona` — bind personaId per thread, draft via InferenceProvider  
6. `safety_outbound` (+ up to 2 persona retries on PERSONA_DEVIATION)  
7. `booking` — deposit transitions / optional deposit wording merge  
8. If HUMAN_REVIEW after evidence → `WaitForHuman`, **no** auto confirmation SMS  
9. `timing` — sampled delays; quiet hold if TimingWorker says so  
10. Advance NEW→GREETING→CONVERSING only if not already on deposit path  
11. `ScheduleDelayed` + `SendMessage` when allowed  

## Timing ranges (m1)

| Kind | ms range |
|------|----------|
| Initial | 45_000–180_000 |
| Follow-up | 20_000–90_000 |
| Batch gap | 3_000–12_000 |

Use `Random` sample inside range — never hardcode a single fixed delay as the product delay.

## Memory (m1)

- In-process `ConcurrentHashMap` `MemoryStore` per `threadId` (v1; no cross-thread CRM).
- Decay: exponential half-life; prune below min confidence.
- Hints are natural language for persona system prompt, not raw dumps.

## Booking / deposit (m2)

```kotlin
// Optional on handleInbound
depositEvidence: DepositEvidenceInput? = null
// type = MANUAL_FLAG | STRIPE_WEBHOOK
// STRIPE_WEBHOOK requires evidenceRef
// markVerified / stripe → VERIFIED path toward HUMAN_REVIEW
```

Progression:

| From | Trigger | To |
|------|---------|-----|
| CONVERSING/GREETING | booking interest keywords | DEPOSIT_REQUESTED |
| DEPOSIT_REQUESTED | structured evidence | DEPOSIT_PENDING |
| DEPOSIT_PENDING | verified evidence | HUMAN_REVIEW |
| HUMAN_REVIEW | HumanDecision.Approve | CONFIRMED (+ confirmation SMS) |
| HUMAN_REVIEW | HumanDecision.Reject | ENDED (+ polite decline) |

**Invariant**: no final confirmation SMS without Approve (orchestrator + human gate).

## Commit hygiene (agent missions)

- Stage only the path the mission allows (e.g. `insidher-v1/core/**`).
- Working tree often has massive `luxe-agent` deletions — **never** include them unless asked.
- Author when requested: `@aegntic <hello@aegntic.com>`.

## Pitfalls

1. **State matrix**: `DEPOSIT_REQUESTED` cannot jump to `HUMAN_REVIEW` — chain via `DEPOSIT_PENDING` (`chainToHumanReview` pattern).
2. **Persona lock**: `PersonaWorker.bindPersona(threadId, personaId)` throws on switch; orchestrator escalates PERSONA_DEVIATION.
3. **Quiet hours**: both AvailabilityChecker (early) and TimingWorker (late) can hold — SMS must stay false.
4. **Test names**: no `;` inside `` `backtick names` ``.
5. **Fake inference**: tests use in-module `FakeInferenceProvider` in `CoreSafetyOrchestratorTest.kt` / m1m2 tests — keep suspend + runBlocking consistent.
