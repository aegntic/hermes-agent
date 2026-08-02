# Insidher workers-backend — deposit + human gate (m2)

**Path:** `02_Showcase/THRESHOLD-INC/insidher-v1/workers-backend/`  
**Stack:** Hono + D1 + Queues + ECDSA device auth + vitest-pool-workers  
**Branch pattern:** `feat/insidher-*` under monorepo `/home/ae/AE`

## Hard product invariants

1. **Confirmation SMS only after `HumanDecision.APPROVE`**  
   - Write `human_decision` audit first, then gate enqueue with `hasApproveDecision()`.  
   - REJECT/ESCALATE must never create a "confirmed" outbound body.
2. **VERIFIED requires evidence** (`STRIPE_WEBHOOK` | `MANUAL_FLAG` + non-empty ref).  
   - Attach via `POST .../evidence` or verify body; refuse bare VERIFIED.
3. **FAILED is terminal for a deposit row** (contracts). Retry = **new PENDING deposit**, not FAILED→PENDING.
4. **Thread CAS:** human decision accepts optional `expectedRevision`; mismatch → 409.
5. **Verify advances thread:** `DEPOSIT_PENDING` → `HUMAN_REVIEW` after VERIFIED.

## Routes (device-auth except webhook)

| Method | Path | Role |
|--------|------|------|
| POST | `/api/threads/:tid/deposits` | create PENDING |
| GET | `/api/threads/:tid/deposits` | list |
| GET | `/api/threads/:tid/deposits/:id` | get |
| PATCH | `/api/threads/:tid/deposits/:id` | status (+ evidence for VERIFIED) |
| POST | `.../deposits/:id/evidence` | upload evidence (PENDING→RECEIVED) |
| POST | `.../deposits/:id/verify` | RECEIVED/PENDING→VERIFIED + thread advance |
| POST | `.../deposits/:id/timeout` | → FAILED reason `evidence_timeout` |
| POST | `.../deposits/:id/decline` | → FAILED reason `client_decline` |
| POST | `.../deposits/:id/retry` | new deposit after FAILED |
| POST | `/api/threads/:tid/decision` | body `{ decision, expectedRevision?, note? }` |
| POST | `/api/threads/:tid/approve\|reject\|escalate` | convenience |

## Audit actions to write

- `deposit` — create / evidence_upload / status_change / retry  
- `deposit_status_change` — legacy status trail  
- `human_decision` — APPROVE | REJECT | ESCALATE  
- `safety_check` — hooks on create/evidence/verify/decision/confirmation (verdict + direction + context)  
- `block_final_sms` — if APPROVE path missing audit  
- `cleanup_expired_deposits` — cron batch summary  

Helpers live in `src/db/audit.ts`: `logSafetyCheck`, `logHumanDecision`, `logDepositAction`, `hasApproveDecision`.

## Deposit status machine (mirror contracts)

```
PENDING  → RECEIVED | FAILED
RECEIVED → VERIFIED | FAILED
VERIFIED → ∅
FAILED   → ∅   # retry creates a new row
```

Cron (`src/cron/cleanup.ts`): expire stale PENDING/RECEIVED via `expireStaleDeposits()` (per-deposit audit).

## Vitest + D1 isolation (durable fix)

**Symptom:** suite teardown  
`Isolated storage failed` / `Expected .sqlite, got …sqlite-shm`  
especially under parallel files with `@cloudflare/vitest-pool-workers`.

**Config (`vitest.config.ts`):**

```ts
poolOptions: {
  workers: {
    isolatedStorage: false,
    singleWorker: true,
    wrangler: { configPath: "./wrangler.toml" },
    miniflare: { d1Databases: { DB: "insidher" }, d1Persist: false },
  },
},
// + test.fileParallelism: false
```

**Helpers:** always `initDatabase(env.DB)` in `setupTestDb` / `clearTestData` — with shared storage, tables must re-exist after deletes; do **not** cache a one-shot `initialized` flag across files when isolation is off.

**Verify loop for backend changes:**

```bash
cd workers-backend
npx vitest run
npx tsc --noEmit
npx wrangler deploy --dry-run
```

## Scope discipline

- Touch **only** `workers-backend/**` when the mission says so (sibling `core`/`android`/`contracts` out of band).  
- Commit author for this product line: `@aegntic <hello@aegntic.com>`.  
- Safety hooks here are **audit-level**, not a full Kotlin `SafetyWorker` port — real verdicts land with inference pipeline work.

## Related code

- `src/db/deposits.ts`, `src/routes/deposits.ts`, `src/routes/threads.ts`  
- Contracts: `DepositStatus` transitions in `insidher-v1/contracts`  
- Core invariant: `InquiryOrchestrator` VAL-SAFETY-043 no final SMS without APPROVE
