# Backend Platform Comparison Criteria

Standard evaluation matrix for serverless/platform decisions in commercial AI showcases.

---

## Core Evaluation Dimensions

### 1. Serverless Functions
| Aspect | What to Check |
|--------|---------------|
| Language Support | JS/TS, Python, Rust, Go, Kotlin/Wasm, JVM |
| Sync Timeout | Free vs Pro limits (10s, 30s, 300s, 800s) |
| Async/Background | Max duration, retry policy, queue integration |
| Cold Start | Typical latency, mitigation (provisioned, edge) |
| Runtime | Node.js, Deno, V8 isolates, custom containers |

### 2. Database
| Aspect | What to Check |
|--------|---------------|
| Type | Postgres, MySQL, SQLite (D1), KV, Document |
| Consistency | ACID, eventual, strong (Durable Objects) |
| Transactions | BEGIN/COMMIT, batch API, isolation levels |
| Branching | Preview deployments with data copy |
| Pricing | Storage, read/write ops, compute hours |
| Migration | Auto-migration, schema management |

### 3. Background Jobs / Queues
| Aspect | What to Check |
|--------|---------------|
| Native Queue | Yes/No, GA vs Beta |
| Delayed Delivery | Max delay (minutes/hours/days) |
| Retry Policy | Exponential backoff, max retries, DLQ |
| Batching | Batch size, timeout, partial failure |
| Ordering | FIFO, per-key ordering |
| Pricing | Ops/month included, overage cost |

### 4. Cron / Scheduled Tasks
| Aspect | What to Check |
|--------|---------------|
| Expression Support | Standard cron, extensions (@hourly) |
| Precision | Per-minute, per-hour, daily only |
| Free Tier | Available on free plan? |
| Max Duration | CPU time vs wall clock |
| Timezone | UTC only or configurable |
| Payload | Can pass data to scheduled fn? |

### 5. Language / Runtime Compatibility
| Aspect | What to Check |
|--------|---------------|
| Kotlin/JVM | Native, Wasm, or not supported |
| Shared Code | KMP feasible? JSON schema only? |
| TypeScript | First-class, type-safe bindings |
| Python | Supported version, package access |
| Rust/Wasm | Toolchain maturity, WASI preview |

### 6. Pricing Model
| Aspect | What to Check |
|--------|---------------|
| Model | Credit-based, usage-based, flat |
| Predictability | Can estimate monthly cost? |
| Free Tier | Requests, CPU, storage, bandwidth |
| Egress Fees | Bandwidth out charges |
| Regional Pricing | AU/US/EU differences |
| Scaling Cost | Linear or step-function |

### 7. Edge vs Origin Runtime
| Aspect | What to Check |
|--------|---------------|
| Edge Runtime | V8 isolates, Deno, custom |
| Node.js Built-ins | fs, path, crypto, process, Buffer |
| Global PoPs | Count, AU presence (Sydney, Melbourne) |
| Latency Profile | P50/P99 from target regions |

### 8. FCM / Push Notifications
| Aspect | What to Check |
|--------|---------------|
| firebase-admin SDK | Works natively? |
| Alternative | HTTP v1 API manual implementation |
| Effort | Lines of code, token management |
| Reliability | Retry, batching, topic support |

### 9. Webhook Handling
| Aspect | What to Check |
|--------|---------------|
| Raw Body Access | Request.text(), arrayBuffer() |
| Size Limit | Max payload (4.5MB, 10MB, etc.) |
| Signature Verification | Stripe, Twilio, custom |
| Timeout | Sync vs async processing |

### 10. Key Limitations (Deal-Breakers)
List per-platform showstoppers for the use case.

---

## Scoring Template

| Dimension | Weight | Platform A | Platform B | Platform C |
|-----------|--------|------------|------------|------------|
| Functions | 20% | | | |
| Database | 15% | | | |
| Queues | 15% | | | |
| Cron | 10% | | | |
| Language | 10% | | | |
| Pricing | 10% | | | |
| Latency | 10% | | | |
| FCM | 5% | | | |
| Webhooks | 5% | | | |
| **Total** | **100%** | | | |

---

## Decision Record Format

```markdown
## Decision: [Platform] for [Project]

**Date**: YYYY-MM-DD
**Context**: [Use case summary]
**Options Considered**: [A, B, C]

**Decision**: [Winner]
**Rationale**:
1. [Reason 1 - maps to weighted criteria]
2. [Reason 2]
3. [Reason 3]

**Caveats**:
1. [Caveat] → [Mitigation]
2. [Caveat] → [Mitigation]
3. [Caveat] → [Mitigation]

**Migration Path** (if not first choice):
[Current → Target steps]

**Revisit Trigger**: [When to re-evaluate]
```

---

## THRESHOLD-INC Specific Weights (Insidher v1)

Based on the booking agent requirements:

| Dimension | Weight | Rationale |
|-----------|--------|-----------|
| **Queues** | **25%** | SMS delays, LLM retries, deposit scheduling need GA queues with delay+DLQ |
| **Cron** | **15%** | Stalled thread checks (5min), cleanup (hourly) — free tier must support per-min |
| **Latency (AU)** | **15%** | Android device in Australia → edge PoP critical |
| **Functions** | **15%** | 30s+ LLM calls need >10s sync or async with response |
| **Database** | **10%** | Conversation state machine needs atomic transitions |
| **Kotlin** | **10%** | Code sharing with Android app (KMP/Wasm) |
| **Pricing** | **5%** | Predictable $5/mo vs credit roulette |
| **FCM** | **3%** | Manual HTTP v1 acceptable (one-time impl) |
| **Webhooks** | **2%** | Standard Stripe/Twilio — all support |

**Result**: Cloudflare Workers wins on Queues (GA), Cron (free), Latency (AU edge), Kotlin/Wasm path, Pricing.

---

*Reference file for commercial-showcase-analysis skill*