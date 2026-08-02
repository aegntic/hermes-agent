# Pre-push checklist

## Structure

- [ ] Top-level folder slug only (e.g. `reformcollective/`)
- [ ] Own `package.json` name `parts-clone-<slug>`
- [ ] `next.config.mjs` (preferred) or working TS config
- [ ] Parts kit: PartText, PartImage, PartMotion, PartSection at minimum
- [ ] `lib/design-tokens.ts` + `lib/site-graph.ts`
- [ ] `PARTS_MANIFEST.json` (source, captureMethod, pages, parts, designTokens, notes)
- [ ] `AGENTS.md` branding rules + design mode + quick brand pass
- [ ] `README.md` run instructions
- [ ] `prompts/README.md` brand-pass order

## Quality bar (before claiming done)

- [ ] Kit rsynced from reform/wonder/lorikeet/akicreate/victorfuruya — not a thin hand-rolled shell
- [ ] Visual compare home + key interiors to `_capture` screenshots
- [ ] If user previously said scrap/not even close → wipe + rsync, do not patch stub

## Content integrity

- [ ] No original client names as live copy
- [ ] No hard-coded Mux/CDN media from source
- [ ] Every text node that matters has a PartText prompt with chunk size + avoid rules
- [ ] Motion types match capture; **per-component motion table** when user asks full animation nuance
- [ ] Product-studio blanks: light/dark toggle + black collab footer when IA warrants
- [ ] Graphic-portfolio blanks: letter matrix + dual rails + works slider/pairs + black talk footer when IA warrants
- [ ] Cinematic art-director blanks: hero plate + scale/split/mega + carve triad when IA warrants
- [ ] **Image style prompts** (grade + composition + role) on PartImage where appropriate — required for Victor class
- [ ] If user asked "use for showcase" / studio: `studio/` restyled to blank DNA + new blank listed

## Verify

- [ ] `npm install --include=dev && env -u NODE_ENV npm run build` exits 0 (required when `NODE_ENV=production`)
- [ ] Live preview: `rm -rf .next` + `env -u NODE_ENV npm run dev` after any production build
- [ ] Routes match site-graph primary pages (full multi-page when user asked full depth)
- [ ] Monorepo README table row added
- [ ] Capture dir not staged
- [ ] `next.config.mjs` has `@` resolve if parent lockfiles exist above the blank
- [ ] Studio build green when showcase was in scope
