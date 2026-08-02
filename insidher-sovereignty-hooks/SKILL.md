---
name: insidher-sovereignty-hooks
description: "Sovereignty coordination hooks and plugins for Insidher: handoff logging, schedule conflict detection, client preference enforcement, audit trail, graceful escalation. Use when extending Schedule tab, decision outcomes, or building autonomous coordination loops."
version: 0.1.0
tags: [insidher, sovereignty, hooks, schedule, audit, coordination]
related_skills: [insidher-client-memory, anita-sovereign-agent, ce-agent-native-architecture]
---

# Insidher Sovereignty Hooks

## Available Hooks
- onSovereigntyHandoff(level, reason, clientId): log + notify
- onScheduleProposal(proposals, clientPrefs): filter conflicts, propose sovereign slots
- onClientPreferenceUpdate(client, key, value): persist + re-inject to Anita
- auditLog(entry): append immutable to vault

## Plugin Points
- Pre-action validation (boundary enforcement)
- Post-decision memory write
- Schedule integration with vault data
- On-device vs cloud decision routing

## Implementation
Register hooks in AnitaCore or main app state.
Persist via EncryptedVault appendLog + client memories.
Expose in ScheduleScreen for visual coordination.

## Agent Use
Anita agent calls hooks during loop for emergent coordination without user intervention.