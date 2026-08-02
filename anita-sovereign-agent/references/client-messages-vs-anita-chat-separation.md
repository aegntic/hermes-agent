# Client Text Messages vs Direct Anita Chat Separation

## Core Distinction (MVP)
- Client text messages = inbound communications from clients, handled in Who Remembers tab.
  - Stored as Inquiry + MemoryEntry (type="inquiry").
  - One-tap auto-reply generates *outbound text to the client* using AnitaCore.generateAutoReply (local templates).
  - UI: per-inquiry card, "Generate reply to client", inline reply display (per-inquiry state e.g. mutableStateMapOf), Copy / Mark as sent.
  - Purpose: respond to client without complex setup.
  - Screen subtitle: "Client text messages • one-tap auto reply to clients (separate from Anita chat)"

- Anita chat = direct conversation with the sovereign agent.
  - Separate tab and state (data class ChatMessage(role: "user"|"anita", text: String); maintain List<ChatMessage>).
  - Render as conversational bubbles: user right-aligned (amber tint), Anita left with "Anita" label.
  - Used for internal tasks: context recall, planning, coordination decisions.
  - Header: "Direct chat with your sovereign agent • separate from client messages"
  - Footer: "This chat is private to you and Anita. Client messages live in Who Remembers."
  - Anita's responses come from the same decide engine but are presented as agent dialogue.

## Why Separate
User requirement (explicit): the text messages from clients and the chat with anita are separate.
The two must not be conflated in UI, state, or mental model.
Mixing leads to confusion between "talking to clients via generated text" and "talking to my agent".

## Implementation Rules
- InquiriesScreen: only client inbound + client-reply generation. Use per-inquiry replies map so generated text appears under the tapped card only. Never share state with Anita tab.
- AnitaScreen: only agent chat history (ChatMessage list). Never label responses as "reply to client". Use role-based layout.
- AnitaCore: shared decision + generate logic is fine; presentation layer enforces separation.
- Headers, subtitles, and button labels must reinforce the split (e.g. "Generate reply to client" vs "Send" in chat).
- When evolving flows, update both screens and the skill references.

## MVP Zero-Setup Auto-Reply
Client path must work with zero config:
- Pure local AnitaCore.generateAutoReply using keyword/context templates.
- Instant, no network, no keys.
- Still wire the full vault memory and decide for richer future paths.
- On-device toggle remains available but not required for basic client texts.

## Pitfalls
- Do not put client auto-reply UI inside Anita chat or vice versa.
- Do not reuse the same "results" list state across the two tabs.
- Always update copy when adding features (e.g. "this chat is private to you and Anita").
- Future: if adding "forward to Anita" from a client message, it should pre-populate the *chat* input only, never merge the lists.

## Session Notes (2026-07)
- Implemented ChatMessage data class exclusively for Anita tab.
- Switched Anita from flat response list to role-based bubble history (user right, Anita left).
- Inquiries uses independent replies map keyed by inquiry text.
- Explicit subtitles and footers added to both screens to satisfy the separation requirement.
- Auto-log of generated client replies via onLog callback to vault.
- User confirmation: "the text messages from clients and the chat with anita are seperate"

This separation was enforced in the Insidher Android MVP evolution.