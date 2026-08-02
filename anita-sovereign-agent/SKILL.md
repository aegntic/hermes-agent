---
name: anita-sovereign-agent
description: "Anita Simpson as sovereign agent: memory-aware decision engine, context injection from vault, JSON schema enforcement, on-device fallback, sovereignty handoff logic. Refactors LuxeCore into AnitaCore with agent loop. Use for Anita tab (distinct chat), client message auto-reply in Who Remembers, decide flow, and autonomous memory processing. Enforces separation between client text messages and direct Anita chat."
version: 0.1.2
tags: [insidher, anita, agent, core, sovereignty, android]
related_skills: [ce-agent-native-architecture, insidher-client-memory, android-dev-workflow]
---

# Anita Sovereign Agent

## Principles (from ce-agent-native-architecture)
- Parity: Anita can do everything user can via vault tools.
- Granularity: Tools = client lookup, memory append, decide.
- Composability: Behavior changed via prompt + memory, not code.
- Emergent: New coordination patterns from accumulated client memory.

## Core Loop
1. Load client context + recent memories from vault.
2. Inject into decision prompt (sovereignty-first, calm premium).
3. Run decide (cloud or on-device).
4. Validate JSON against schema.
5. Execute action (log, store memory, schedule proposal).
6. Record handoff if any.
7. Append outcome to client memory.

## Key Components
- AnitaCore (refactor of LuxeCore): decideWithContext(inquiry, clientContext, useOnDevice)
- OnDeviceAnita stub for quantized inference.
- MemoryInjector: turns MemoryEntry list into prompt text (e.g. injectMemoryContext).
- HandoffController: levels ai/human/full.

## Schema
Use/enforce AnitaSchema.

## Hooks/Plugins
- preDecideHook(client, inquiry)
- postActionHook(action, memoryEntry)
- sovereigntyEscalationHook(level)

## Android Integration
Call from AnitaScreen chat, Inquiries "Ask Anita", background cron for pending memories.

See references/android-vault-integration.md for the exact Kotlin + SQLCipher pattern (getClientContext, appendMemory for inquiry/decision, decideWithContext call site, vault table extensions, Client/MemoryEntry models) that implements the Core Loop.

## Separation of Concerns (MVP Requirement)
Client text messages and the chat with Anita must remain architecturally and visually separate.

- **Client text messages** (inbound from clients): exclusively in Who Remembers / InquiriesScreen. Store as Inquiry/MemoryEntry type="inquiry". Use one-tap "Generate reply to client" that calls AnitaCore.generateAutoReply() to produce outbound client-facing text. Display generated reply under the specific inquiry card only. "Copy" and "Mark as sent" actions are client-comm focused.

- **Direct Anita chat**: separate tab (AnitaScreen). Maintain its own ChatMessage history (user vs anita roles). Present as natural conversation bubbles. Use decideWithContext + reply but render as Anita's spoken response. Header and footer must explicitly state "separate from client messages". Use for internal coordination, memory recall, planning — not for crafting client replies.

Pitfall: Mixing the two (e.g. showing client auto-reply generation inside Anita chat, or treating Anita chat as just another "Ask Anita for client reply") confuses the user's mental model of sovereign agent vs client comms. Always keep UIs, copy, and state separate. Update tab headers and screen subtitles to reinforce the distinction every time the flows evolve.

## MVP Auto-Reply Pattern (Zero-Setup Client Texts)
For basic auto-reply with text (no complex user setup):
- Local rule-based generation in AnitaCore.generateAutoReply(inquiry, action, clientContext) using templates tailored by context/keywords.
- Produces calm, premium, professional client-facing text instantly.
- No API keys, no LLM calls, no model download for the client-reply path.
- Still support useOnDevice toggle and full decide path for richer cases.
- Anita chat can reuse the reply text but presents it conversationally, never as "client reply".

See also insidher-client-memory for the client side and references/client-messages-vs-anita-chat-separation.md.

## On-Device Path
Stub ready for GGUF/TFLite. Toggle in MainApp already exists.