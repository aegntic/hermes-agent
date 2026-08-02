# Insidher Product Scope Pattern

Template used for "comprehensive markdown doc with clearly defined goals and purpose" requests. Copy and adapt per product.

---

## Standard Structure (copy order)

1. **Purpose** — one sentence
2. **Problem** — what professionals lose time/prestige to
3. **Goals**
   - Product goals (numbered)
   - Non-goals (explicit)
   - Success metrics (table with MVP→v1 targets)
4. **Product Identity**
   - Brand voice
   - Dual-agent model table (client-facing vs owner-facing) — hard rules
   - Philosophy one-liner
5. **Core Personas** (5 rows)
6. **Primary User Journeys** (4 numbered flows)
7. **Feature Scope**
   - MVP (checkbox list)
   - v1 (checkbox list)
   - Later/optional
8. **Platforms** — strategy table, platform-specific notes, parity bar
9. **Visual System** (3D obsidian + marble + amber-gold)
   - Material language
   - Implementation requirements
   - Non-visual luxury
10. **Privacy, Security, Sovereignty**
    - Principals
    - Threat classes
    - Compliance checklist
11. **Owner PA Behavior** (Anita)
    - Responsibilities
    - Interface rules
    - Output quality bar
12. **Client-Facing Receptionist** (Customizable)
    - MVP fields
    - v1 fields
    - Channel behaviors
13. **Monetization**
    - Subscription tiers table
    - Rules
    - Referral incentives (referee/referrer, fraud controls, dashboard, legal)
14. **Architecture Outline** (ASCII + subsystem table)
15. **Data Model** (conceptual entities)
16. **Work Packages for Independent Agents** — **this is the key agent-ready section**
    - WP-00 governance
    - WP-01 architecture decision
    - WP-02 design system
    - WP-03 auth
    - ... through WP-24
    - Each WP: Owner agent type, Inputs, Outputs, DoD checkboxes
17. **Cross-Agent Contracts** (non-negotiables)
18. **Dependencies** (ASCII DAG)
19. **MVP Acceptance Criteria** (numbered)
20. **Risks & Mitigations** (table)
21. **Open Product Decisions** (numbered)
22. **Current Codebase Reality** (honesty section)
23. **How to Use with Smaller Agents** (kickoff prompt fragment)
24. **Glossary** (table)
25. **One-Page Pitch** (copy bank)
26. **Document Control** (table)

---

## Writing Rules

- **Dual-agent separation** is non-negotiable: never merge threads, always label drafts, audit path visible.
- **MVP first** — no enterprise creep.
- **Work packages** are atomic: independent agent takes ONE WP, finishes DoD, moves on.
- **Theme tokens only** — no random palette invention.
- **No secrets in git** — keys, signing, .env local only.
- **API contracts versioned** — OpenAPI or shared types module.
- **Document deviations** in `docs/decisions/` ADRs.
- **Location**: `docs/PRODUCTNAME_PRODUCT_SCOPE.md` in project root.
- **README link**: update project README to point to scope doc.

---

## Kickoff Prompt Fragment (paste into sub-agent)

> Implement WP-XX only. Respect dual-agent separation. [Owner agent] is [client-facing | owner-facing only]. Theme tokens only. Return DoD checklist. API contracts in `docs/api/` or shared types module.

---

## Example Scope Doc from This Session

See: `02_Showcase/THRESHOLD-INC/luxe-agent/docs/INSIDHER_PRODUCT_SCOPE.md`

Sections 1-26 as defined above. 24 work packages (WP-00 through WP-23). Cross-agent contracts in §17. Dependency DAG in §18. MVP acceptance in §19.