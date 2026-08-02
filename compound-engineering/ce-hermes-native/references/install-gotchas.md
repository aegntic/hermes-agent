# CE tool install gotchas (this Linux host)

Observed while making compound-engineering Hermes-native. Toolchain:
`go` at `/usr/lib/go`, `cargo` at `~/.cargo/bin`, npm at `~/.npm-global/bin`,
`ffmpeg` present, `ttyd` already at `~/.local/bin` (vhs runtime dep).

## vhs (charmbracelet/vhs)
- `go install github.com/charmbracelet/vhs@latest` fails with
  `go: cannot find GOROOT directory: /home/ae/.local/go` unless GOROOT is set.
- Fix: `export GOROOT=/usr/lib/go` (and put `/usr/lib/go/bin` on PATH) before
  `go install`. Lands at `~/go/bin/vhs`. v0.11.0 installed.
- Runtime needs `ttyd` — already present here; if missing, install ttyd
  separately (vhs records a terminal via ttyd + ffmpeg).

## silicon (Aloxaf/silicon)
- `cargo install silicon` fails at link time:
  `cannot find -lxcb-shape` / `cannot find -lxcb-xfixes`.
- The runtime `.so.0` libs exist but the linker needs the `-dev` symlinks.
- Fix: `sudo apt-get install -y libxcb-shape0-dev libxcb-xfixes0-dev`
  (apt needs sudo on this host). Then `cargo install silicon` succeeds.
  v0.5.2 installed at `~/.cargo/bin/silicon`.

## ast-grep (CLI + agent skill)
- CLI: `npm i -g @ast-grep/cli` → `~/npm-global/bin/ast-grep`, v0.44.1.
- Agent skill: `npx --yes skills add ast-grep/agent-skill -g -y` may print
  "Failed to install ... PromptScript does not support global skill
  installation" — but the skill STILL lands in `~/.hermes/skills/ast-grep`
  (via `~/.agents/skills/ast-grep` symlink). Verify with
  `ls -d ~/.hermes/skills/ast-grep`; do not re-run the failed command.

## Verify
```
export PATH="$HOME/go/bin:$HOME/.cargo/bin:$HOME/.npm-global/bin:/usr/lib/go/bin:$PATH"
vhs --version; silicon --version; ast-grep --version
ls -d ~/.hermes/skills/ast-grep
bash ~/.hermes/skills/compound-engineering/ce-setup/scripts/check-health
# expect: ✅ All clear  7/7 tools  1/1 skills
```
