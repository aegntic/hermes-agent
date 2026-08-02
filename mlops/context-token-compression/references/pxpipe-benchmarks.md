# pxpipe benchmarks & caveats (from teamchong/pxpipe README)

## Density math
- Image token cost = f(pixels), independent of text inside.
- Dense content: ~3.1 chars / image-token vs ~1 char / text-token on real
  Claude Code traffic.
- Worked example: ~48k chars of system prompt + tool docs ≈ 25k tokens as text,
  ≈ 2.7k image tokens as one dense page (100/100 render).

## Context-window capacity (measured live, not hand-typed)
- Fable 5 [1m] + pxpipe: ~19.0M chars (~4.8× the text-only ~4M-char ceiling).
- Gemini 3.6 Flash + pxpipe: ~21.3M chars (~5.3×).
- Regenerate with `npx tsx scripts/gen-context-chart.ts`.

## Demo outcome (Fable 5 default, 100/100 reader)
- pxpipe counts an exact token 10/10 across 39 imaged filler files (matches grep
  line-for-line), gets multi-step ledger arithmetic right.
- Session ends at $6.06 with context to spare (73.5k/1M) vs $42.21 at 96% full.
- Caveat visible in the clip: the pxpipe arm needed a nudge to match the requested
  one-line output format — image context can drift on formatting instructions.

## The decisive failure mode (why it is gated)
- Opus 4.8 (disabled by default): text needles read fine on both arms, but the
  IMAGED phrase-count does NOT read on Opus — and pxpipe SAYS SO instead of
  fabricating a number.
- Misread rate is why Opus is off by default. Only run image-as-context on a
  reader strong enough to OCR its own context.

## Honest measurement
- pxpipe logs each request's token count vs a free `count_tokens` counterfactual to
  `~/.pxpipe/events.jsonl`. The durable number is the per-request token cut, not
  the dollar figure (prices move, workloads differ).
