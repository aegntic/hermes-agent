---
name: autonomous-cash-os
description: Build and operate fully autonomous, one-person cash-flow businesses that generate real revenue in 24-48 hours with zero employees. Combines compound-engineering, Factory droids, real payment rails, X distribution, and existing user projects into repeatable systems.
---

# Autonomous Cash OS

Framework for building real-money, zero-labor businesses that actually ship and monetize fast.

## Core Constraints (Non-Negotiable)
- 24-48 hours to first real cash or delete the idea
- Zero employees — only systems
- Real payments and real delivery (no simulations)
- Must leverage user's existing indexed projects when possible
- Every unit of work must make the next unit easier

## Key Components
- Compound-engineering as the primary methodology
- Factory droid system for execution
- Real Stripe integration for payments
- X posting as primary distribution and sales channel
- Subagent scanning for real-time pain discovery on Reddit and X

## Execution Rules
- Always move to real execution quickly
- Use existing projects (yt-autonomous, polymarket-auto, etc.) as foundation
- Never present placeholder or simulated revenue as progress
- When user gives green light / full access, act decisively without repeated confirmation

## References
- `references/24h-cash-rules.md` — strict constraints and red lines
- `references/real-stripe-pattern.md` — how to wire real payments
- `references/x-distribution.md` — using X posting for validation and sales

This skill governs all future autonomous cash business work.

## Absorbed Sub-Workflows (from consolidated siblings)

### Revenue Execution Mode
When user gives explicit "green light" / autonomy signals ("you can handle all that", "you are green lit", "run without me for several hours", "no more questions"), shift immediately to visible execution **with zero clarification questions**. 

Hard rule: Once a clear goal is stated, the agent must execute autonomously for multiple hours without asking for input, even when details are ambiguous. Clarification is only permitted when the ambiguity would change which tool to call. All other gaps are resolved by best-judgement defaults that favor forward motion and real execution.

Prioritize actions that produce real money or customer-facing movement in 24-48h. Never end sessions with only plans or simulations.

### Monetisation Inventory & Surface Classification
Build numbered hierarchical inventories of personal creative/intellectual output. Split "My Work" vs "Not My Work" (exclude client work, keys, sensitive data). Use iterative numbered tree reviews; expand only on explicit user request. Maintain sequential numbering across categories. Store classification in `~/.hermes/monetisation-config.json`.

### Auto Sov Ops / Engine Patterns
Emphasize extreme leverage, systems-over-labor, 24-48h cash cycles, Factory droids + compound-engineering + caveman copy. Every sale must improve the template library. Real payment rails (Stripe) and X distribution are non-negotiable first-class components.

**Paths (renamed 2026-07-15):** lab OS = `/home/ae/AE/01_Laboratory/auto-sov-ops` (was `sovereign-operator`). Runtime package = `obsidian-indexer` → `src.auto_sov_ops`, DB `config/auto-sov-ops.db`. Resolve legacy "sovereign-operator" to auto-sov-ops unless user means the old GitHub name. Bulk renames → skill `product-identifier-rename`.

### Autonomous Execution Protocol (absorbed from autonomous-execution)
Never state "executing now", "working on it", or "this will run" without an immediate, visible tool call that produces observable progress or output in the same turn.

When User Requests Long Autonomous Runs
- Only emit statements that are immediately followed by tool calls.
- Prefer real file output, video generation, or concrete results over plans, command lists, or "ready to" scaffolding.
- If the task cannot produce the desired artifact (e.g. video) in the current step, state the exact blocker and the smallest next concrete action — do not promise future phases.

Communication Style
- Short status only after tool results.
- No filler phrases that sound like progress without action.
- When user corrects approach mid-session, embed the correction into this skill immediately.

Pitfalls to Avoid
- Vague forward-looking statements ("I am building X that will produce Y").
- Treating command emission or dataset prep as the end goal when user has asked for final artifacts (video, rendered output, etc.).
- Over-promising autonomous completion when the actual generation step requires interactive notebooks or external quotas.

Related Skills
- autonomous-youtube-pipeline (primary consumer of this behavior)