# Booking Agent Spec Template

Standard structure for specifying an SMS-based conversational booking agent with human-in-the-loop deposit confirmation.

---

## Document Header

```markdown
# [Product] v1 — [Agent Name] Spec

**Version:** 1.x
**Date:** YYYY-MM-DD
**Status:** [Draft | Ready for Orchestrator Execution | Locked]
**Owner:** [Name]
```

---

## Core Sections (Required)

### 1. Objective (1 paragraph)
What the agent does end-to-end. Include the **Critical Constraint** — the one thing that must never happen.

### 2. Core Job to be Done (numbered steps)
5-7 steps from inbound trigger to final confirmation.

### 3. Non-Negotiable Constraints (bulleted)
- Client never detects AI
- Persona consistency enforced
- Human gate required before final action
- Channel/scope boundaries (SMS-only, deposit-focused, etc.)

### 4. Architecture: Orchestrator + Workers + Validators

```
Orchestrator
├── PersonaWorker      (tone, vocabulary, boundaries)
├── TimingWorker       (delays, batching, quiet hours)
├── BookingWorker      (deposit progression, state machine)
├── MemoryWorker       (short-term thread continuity)
└── SafetyWorker       (injection, coercion, boundaries)

Validators (MUST PASS before outbound)
├── PersonaConsistencyValidator
├── AIDetectionValidator
├── BookingSafetyValidator
├── DepositLogicValidator
└── HumanGateValidator
```

### 5. State Machine (v1)

```mermaid
stateDiagram-v2
    RECEIVED --> PERSONA_PROCESSING
    PERSONA_PROCESSING --> SAFETY_CHECK
    SAFETY_CHECK --> TIMING_CALCULATION
    TIMING_CALCULATION --> SEND
    SEND --> DEPOSIT_REQUESTED
    DEPOSIT_REQUESTED --> DEPOSIT_RECEIVED
    DEPOSIT_RECEIVED --> HUMAN_CONFIRMATION_GATE
    HUMAN_CONFIRMATION_GATE --> FINAL_CONFIRMATION_SENT
    
    state TERMINAL {
        CONFIRMED
        ENDED
        ESCALATED
    }
```

**Define:**
- All states (10-15 typical)
- Valid transitions (table or diagram)
- Terminal states
- Active states (for stall detection)

### 6. Phase 1 Scope (Strict)

| In Scope | Out of Scope (v1) |
|----------|-------------------|
| Persona-consistent SMS | Long-term CRM memory |
| Human-like timing | Calendar integration |
| Deposit progression | Multiple personas |
| Human alert + 1-tap confirm | Proactive/outbound |
| Within-thread memory | Ride booking, ad posting |

### 7. Inference Decision (Locked)

```markdown
**Default Backend:** [Provider] with [Model Class]
- Provider/model hidden from user
- Abstraction layer: `InferenceProvider` interface
- Retry + fallback within provider
- Migration path to [Future Provider] documented
```

### 8. Success Criteria (Measurable)
1. Naturalness: [%] conversations pass human review
2. Conversion: [%] inquiries reach deposit stage
3. Human touch: Only at final confirmation (or safety escalation)
4. Safety: Zero persona breaks / unkeepable promises

### 9. Blocking Ambiguities (Must Resolve Before Build)
- [ ] How is persona defined/stored? (file, prompt, structured)
- [ ] What constitutes "deposit received"? (webhook, manual, bank)
- [ ] Escalation triggers vs. AI continuation boundaries
- [ ] Exact tone/boundaries per persona (provided per user/ad)

---

## Optional Sections

### 10. Worker Specifications (if detailed)

#### PersonaWorker
- Input: `PersonaProfile`, `ClientMessage`, `MemoryHints`
- Output: `PersonaOutput { responseText, confidence }`
- Constraints: Block AI tells, corporate language, over-promising

#### TimingWorker
- Input: `TimingKind` (INITIAL/FOLLOW_UP), `AvailabilityPolicy`, `now`
- Output: `TimingOutput { delayMs, batchGapMs, shouldHold }`
- Policy: Variable delays, quiet hours hold, no fixed intervals

#### BookingWorker
- Input: `ThreadContext`, `ClientMessage`, `PersonaProfile`, `DepositEvidence`
- Output: `BookingEvaluation { targetState, depositPrompt, depositRequested, waitForHuman, alert }`
- State machine driver

#### MemoryWorker
- `observe(threadId, text, timestamp)`
- `naturalHints(threadId, now)` → short contextual phrases
- `store(threadId, key, value, timestamp, confidence)`

#### SafetyWorker
- `evaluateInbound(threadId, text, priorChallenges, recentCount)` → `SafetyCheckResult`
- `evaluateOutbound(threadId, text, deflectionAllowed)` → `SafetyCheckResult`
- `deflection()` → safe off-topic response

### 11. Validator Specifications

| Validator | Input | Pass Condition | Fail Action |
|-----------|-------|----------------|-------------|
| PersonaConsistency | Draft + PersonaProfile | Tone/vocab/boundaries match | Block/Redraft |
| AIDetection | Draft | No robotic/corporate tells | Block/Redraft |
| BookingSafety | Draft + State | No unkeepable promises | Block/Escalate |
| DepositLogic | BookingEval | Amount/currency/terms correct | Block |
| HumanGate | State == HUMAN_REVIEW | HumanDecision provided | Hold |

### 12. Data Models (Reference Contracts)

```kotlin
// ThreadState sealed class (14 variants)
sealed class ThreadState {
    data class NEW(...)
    data class GREETING(...)
    // ... CONVERSING, DEPOSIT_REQUESTED, DEPOSIT_PENDING,
    // HUMAN_REVIEW, CONFIRMED, ESCALATED, ENDED, STALLED,
    // AI_CHALLENGED, COOLDOWN
}

// DepositStatus
enum class DepositStatus { PENDING, RECEIVED, VERIFIED, FAILED }

// HumanDecision
sealed class HumanDecision {
    data class Approve(...)
    data class Reject(...)
    data class Escalate(...)
}

// PersonaProfile
data class PersonaProfile(
    val name: String,
    val tone: String,
    val vocabulary: List<String>,
    val offerings: List<String>,
    val depositWording: String?,
    val boundaries: List<String>?,
    val availabilityPolicy: AvailabilityPolicy
)
```

### 13. Orchestrator Algorithm (Pseudocode)

```kotlin
suspend fun handleInbound(context, message, persona, humanDecision?, depositEvidence?):
    // 1. Terminal check
    if context.state in [ENDED, ESCALATED]: return NoAction
    
    // 2. Human gate
    if context.state == HUMAN_REVIEW:
        return handleHumanReview(context, humanDecision)
    
    // 3. Safety inbound
    inboundSafety = safety.evaluateInbound(...)
    if inboundSafety.verdict == BLOCK: return escalate(...)
    if inboundSafety.verdict == ESCALATE:
        if AI_CHALLENGE: return handleAiChallenge(...)
        if RATE_LIMIT: return cooldown(...)
        return escalate(...)
    
    // 4. Quiet hours
    if availability.isQuietHours(persona.policy, now):
        return hold()
    
    // 5. Memory
    memory.observe(context.id, message.body, now)
    hints = memory.naturalHints(context.id, now)
    
    // 6. Persona draft
    draft = persona.draft(persona, message.body, hints, context.id)
    
    // 7. Safety outbound (with retry on persona deviation)
    outbound = safety.evaluateOutbound(context.id, draft.responseText)
    retry up to 2x on PERSONA_DEVIATION with "reply naturally" hint
    
    // 8. Booking progression
    booking = booking.evaluate(context, message.body, persona, now, depositEvidence)
    context = applyTransitions(context, booking)
    
    // 9. Human gate for deposit
    if context.state == HUMAN_REVIEW or booking.waitForHuman:
        return waitForHuman(context, booking.alert)
    
    // 10. Timing
    timing = timing.compute(kind, persona.policy, now)
    if timing.shouldHold: return hold()
    
    // 11. Conversation advance
    context = advanceState(context)
    
    // 12. Final confirmation guard
    if looksLikeConfirmation(outboundText) and humanDecision != APPROVE:
        return blockFinalSms(context, booking.alert)
    
    // 13. Send with delay
    return scheduleAndSend(agentMessage, timing.delayMs)
```

---

## Example: Insidher v1 Booking Agent Spec

See: `/home/ae/AE/02_Showcase/THRESHOLD-INC/insidher-v1-booking-agent-spec.md`

---

## Orchestrator Task Breakdown Template

```markdown
# [Product] v1 — Orchestrator Task Breakdown

## Phase 0: Foundations & Contracts
- Mission 0.1: Define Core Data Models & Contracts
- Mission 0.2: Implement State Machine + Orchestrator Skeleton
- Mission 0.3: Build Safety & Human Gate Foundation

## Phase 1A: Persona & Human-Like Conversation
- Mission 1.1: PersonaWorker + Strict Tone Matching
- Mission 1.2: TimingWorker — Human-Like Response Pacing
- Mission 1.3: MemoryWorker — Within-Thread Continuity
- Mission 1.4: BookingWorker — Deposit Progression

## Phase 1B: Integration & Human-in-the-Loop
- Mission 1.5: Full Orchestrator Integration + Inference Provider
- Mission 1.6: Human Alert + One-Tap Confirmation

## Phase 2: Hardening
- Mission 2.1: Comprehensive Validator Suite
- Mission 2.2: Synthetic Conversation Testing

## Definition of Done
- [ ] Real conversations feel natural
- [ ] System guides to deposit
- [ ] Human confirms with one action
- [ ] Final SMS only after human approval
- [ ] Client cannot detect automation
```

See: `/home/ae/AE/02_Showcase/THRESHOLD-INC/insidher-v1-orchestrator-task-breakdown.md`

---

## Anti-Patterns to Avoid

| Anti-Pattern | Correct Approach |
|--------------|------------------|
| Exposing model selection to user | Hidden behind `InferenceProvider` |
| Mixing client-facing and owner-facing threads | Separate surfaces, separate data models |
| Sending final confirmation without human gate | `HumanGateValidator` blocks at orchestrator |
| Fixed delays (always 2s) | `TimingWorker` with variable, policy-aware delays |
| No memory between messages | `MemoryWorker.observe()` + `naturalHints()` |
| Single state "CONVERSING" | 14-state machine with valid transitions |
| No safety on outbound | `SafetyWorker.evaluateOutbound()` every message |
| Deposit logic in persona prompt | `BookingWorker` owns state machine + prompts |

---

*Reference file for commercial-showcase-analysis skill*