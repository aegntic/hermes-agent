---
name: autonomous-execution-protocol
description: Protocol for handling user requests that require multi-hour autonomous execution with zero follow-up questions. Captures the explicit "clear all clarifications now so I can run without input" pattern and the supporting decision rules.
version: 0.1.0
---

# Autonomous Execution Protocol

## Trigger
User explicitly states they want the agent to run for "several hours", "without needing my input", "no more questions", or similar language indicating a long uninterrupted autonomous session.

## Mandatory First Action
When this trigger fires, the agent MUST either:
1. Use the `clarify` tool with all open questions that could block multi-hour progress, **or**
2. Make an explicit best-judgement decision, document the assumption, and proceed without further clarification.

## Decision Rules
- If the clarify call times out or receives no response, treat it as permission to use best judgement and continue.
- Never surface new clarification questions later in the run.
- All assumptions made must be recorded in the final handoff message.
- Prefer real execution paths over simulation when the user has previously expressed frustration with simulations.

## Integration with Other Skills
This protocol takes precedence over normal "ask clarifying questions" behavior in any skill that involves long-running autonomous work (youtube pipeline, cash-os missions, agent swarms, etc.).

## References
- See `references/long-autonomous-run-checklist.md` for the standard pre-flight question list used when this protocol is triggered.
