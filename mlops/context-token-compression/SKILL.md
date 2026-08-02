---
name: context-token-compression
description: >-
  Cut agent API token cost by rendering bulky repeated context (system prompt,
  tool schemas, long history) as compact images before the request leaves the
  machine. Triggers on "reduce token usage", "lower the Claude Code / API bill",
  "context window too small", "render context as an image". Covers the pxpipe
  technique, its fixed-image-token math, and the critical vision-lossy caveat.
---

# Context Token Compression (image-as-context)

## Core idea
An image's token cost is fixed by its pixel dimensions, not by how much text it
holds. Dense content (code, JSON, tool docs) packs ~3.1 chars per image-token vs
~1 char per text-token on real Claude Code traffic. So a local proxy that rewrites
the bulky, *repeated* parts of each request (system prompt, tool schemas, history
blobs) into compact PNGs before the call leaves the machine can cut input tokens
dramatically — pxpipe reports ~59–70% lower end-to-end bill on Fable 5.

## When it pays off
- Long system prompts + tool schemas re-sent EVERY turn (API agents, Claude Code).
- Context that doesn't change between calls but is re-dumped each request.
The savings shrink to near-zero when context isn't re-sent constantly, and the
misread risk stays — so it is NOT free money for normal chat sessions.

## The hard caveat (do not skip)
The model reads the image through its VISION channel, which is LOSSY on dense text.
- pxpipe itself misreads imaged phrase-counts on Opus 4.8 and ADMITS it instead of
  fabricating — that misread rate is why vision-reading context is gated.
- Only use this where the reader is strong enough to OCR its own context
  (Fable 5 "100/100" reader, not Opus).
- Never use for content where byte-exact recall matters (ledgers, IDs, code that
  must compile from the image).
Verify per-request with a token counter before trusting any savings claim.

## Reference implementation shape (pxpipe)
- Local proxy in front of the API endpoint.
- Reflows system prompt + tool docs into one dense page, instruction banner on top,
  newline markers (↵) so the model can recount lines.
- Logs per-request token count vs a `count_tokens` counterfactual to
  `~/.pxpipe/events.jsonl` so the REAL cut is measured, not assumed.
- Repo: github.com/teamchong/pxpipe

## Measuring honestly
Never claim savings from the vendor's marketing number. Re-run your own workload
through a token counter with and without the transform; the durable metric is the
per-request token cut, not the dollar figure (prices move).

## Pitfalls
- Vision misread on exact text → gate on reader quality first.
- Reusing an existing proxy beats writing your own — check if your agent framework
  already supports image-context before building a new one.
- One-liner assumption: "images are cheaper than text" is ONLY true for repeated,
  high-density, low-precision-recall context. Plain chat history is usually worse
  as images.

## References
- `references/pxpipe-benchmarks.md` — exact density numbers, demo outcomes, and the
  Opus misread caveat, pulled from the pxpipe README.
