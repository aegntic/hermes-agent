# Live-sync Fallback Snippet

## Observable state lines when tail abort occurs

Typical good output to capture as evidence when `tail -c` aborts:

- `gbrain timeline fed from SOLDEXTER`
- `gbrain timeline fed from ALPHA-EXITS`
- `live-sync once complete -> /home/ae/obsidian-alpha-vault + gbrain`
- any `Projects:` / `Files:` / `Duplicates:` / `Errors:` summary lines

## Minimum viable recording

If stdout is partial, preserve:
1) last `gbrain timeline fed from` line
2) last `live-sync once complete ->` line
3) final `Errors:` count

## Fallback pivot trigger

Pivot to `/home/ae/obsidian-alpha-vault` or `/home/ae/alpha-logs` read-only inspection when:
- live-sync ends with abort-style tail error and there is no further progress on retry
- vault export reports `Errors: >0` or `Files: 0` when this run already expects disk state

## Report wording short pattern

`live-sync abort non-fatal; timeline emitted from SOLDEXTER/ALPHA-EXITS; pivot to vault read-only`
