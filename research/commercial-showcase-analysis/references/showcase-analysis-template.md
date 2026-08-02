# Commercial Showcase Analysis Template

Use this template when analyzing any commercial AI showcase project.

---

## 1. Executive Summary

**Showcase Name**: [e.g., THRESHOLD-INC]
**Location**: [e.g., /home/ae/AE/02_Showcase/THRESHOLD-INC/]
**Primary Product**: [e.g., Insidher - private receptionist + sovereign PA]
**Analysis Date**: [YYYY-MM-DD]

**One-paragraph summary**:

---

## 2. Project Inventory

| Sub-project | Type | Package/Framework | Key Files | Status |
|-------------|------|-------------------|-----------|--------|
|             |      |                   |           |        |
|             |      |                   |           |        |
|             |      |                   |           |        |

---

## 3. Android App Evolution

### Version History

| Version | Package | Min/Target SDK | Key Changes | Build System |
|---------|---------|----------------|-------------|--------------|
|         |         |                |             |              |
|         |         |                |             |              |

### Architecture Comparison

| Component | v1 (insidher-v1) | v2 (admin) | Notes |
|-----------|------------------|------------|-------|
| UI Framework | Compose | Compose | |
| DI | Manual (Modules) | Hilt? | |
| Auth | ECDSA Keystore | ECDSA Keystore | |
| Networking | OkHttp + Serialization | OkHttp + Gson | |
| Background | WorkManager | WorkManager | |
| Database | Room? | SQLCipher | |
| Theme | Obsidian/Marble | Obsidian/Marble | |

---

## 4. Agent Specification

### Dual-Agent Model

| Surface | Name | Audience | Purpose |
|---------|------|----------|---------|
| Client-facing | [Receptionist] | Clients | Intake, scheduling, boundaries |
| Owner-facing | [Anita] | Owner | Memory, drafts, coordination, vault |

### State Machine

```
[States and transitions]
```

### Worker Pipeline

| Worker | Responsibility | Input | Output |
|--------|---------------|-------|--------|
| SafetyWorker | Inbound/outbound safety | Text, context | Verdict (Safe/Block/Escalate) |
| MemoryWorker | Thread memory | Messages | Natural hints |
| PersonaWorker | LLM reply drafting | Persona, text, hints | Draft response |
| BookingWorker | Deposit progression | Context, evidence | State transitions |
| TimingWorker | Human-like delays | Policy, now | Delay ms, batch gap |

### Validators (Pre-Send Gates)

- [ ] PersonaConsistencyValidator
- [ ] AIDetectionValidator
- [ ] BookingSafetyValidator
- [ ] DepositLogicValidator
- [ ] HumanGateValidator

### Inference Backend

- **Provider**: [OpenRouter / xAI / Local]
- **Primary Model**: [model-id]
- **Fallback Chain**: [model1 → model2 → model3]
- **Abstraction**: [InferenceProvider interface]

---

## 5. Backend Platform Decision

### Comparison Matrix

| Criterion | Platform A | Platform B | Platform C | Winner |
|-----------|------------|------------|------------|--------|
| Functions |            |            |            |        |
| Database  |            |            |            |        |
| Queues    |            |            |            |        |
| Cron      |            |            |            |        |
| Kotlin    |            |            |            |        |
| Pricing   |            |            |            |        |
| Latency   |            |            |            |        |
| FCM       |            |            |            |        |

### Recommendation

**Winner**: [Platform]
**Top 3 Reasons**:
1.
2.
3.

**Caveats & Mitigations**:
1. Caveat → Mitigation
2. Caveat → Mitigation
3. Caveat → Mitigation

**Migration Path**: [Current → Target]

---

## 6. Validation Readiness

| Surface | Toolchain | Test Command | Expected Time | Status | Blocker |
|---------|-----------|--------------|---------------|--------|---------|
| Kotlin/Gradle | Java 21, Gradle 8.7, Kotlin 1.9.24 | `./gradlew test` | ~45s |  |  |
| Workers | Node 24, Wrangler 4.111, Vitest 4.1 | `npm test` | ~10s |  |  |
| Android Emulator | SDK 34, AVD luxe-preview | `emulator -avd luxe-preview -no-window` | ~19s boot |  |  |
| ADB SMS | ADB 37.0.0 | `adb emu sms send ...` | <1s |  |  |
| Resources | 60GB RAM, 24 cores | `free -h` | N/A |  |  |

**Overall**: [READY / BLOCKED]

---

## 7. Commercial Viability Assessment

### Strengths
- 
- 
- 

### Gaps (Pre-Launch)
- 
- 
- 

### Go-to-Market Readiness
| Aspect | Score (1-5) | Notes |
|--------|-------------|-------|
| Product Definition |  |  |
| Technical Foundation |  |  |
| Design System |  |  |
| Monetization |  |  |
| Platform Coverage |  |  |
| Validation Pipeline |  |  |
| Documentation |  |  |

### Income Path
- **Primary**: [Subscription tiers / One-time / Usage]
- **Secondary**: [Referrals / Marketplace / Enterprise]
- **Demo Ready**: [Yes/No - e.g., studio has Stripe checkout live]

---

## 8. Key Files Reference

```
showcase-root/
├── spec-docs/
│   ├── booking-agent-spec.md
│   ├── backend-comparison.md
│   ├── validation-readiness.md
│   └── ...
├── android-app/
├── core/
├── contracts/
├── workers-backend/
└── studio/
```

---

*Template version: 1.0.0 — Part of commercial-showcase-analysis skill*