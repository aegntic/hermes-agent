---
name: third-party-cli-integration
description: Install CLI tools from GitHub repos that also bundle a SKILL.md. Covers npm global install fallback, companion CLIs, OAuth device flow auth, and post-install verification chain.
version: 1.0.0
category: software-development
---

# Third-Party CLI Integration

Install CLI tools from GitHub repos that provide both an installable CLI (npm) and a bundled SKILL.md. Use when the user drops a GitHub repo reference (`gh/org/repo`) for a CLI-first tool.

## Workflow

### 1. Clone and discover structure

```bash
git clone --depth 1 <github-url> /tmp/<repo>
ls /tmp/<repo>/
```

Check what's in the repo:
- `package.json` with `bin` → it's an npm CLI tool
- `SKILL.md` at root → has a bundled skill
- `skills/<name>/SKILL.md` → skill in subfolder (often symlinked to root)
- `.claude-plugin/` → Claude Code plugin config (can ignore for Hermes)

### 2. Install the CLI

```bash
# npm -g works even when pnpm global bin isn't in PATH
npm install -g <package-name>

# Verify on PATH
which <command>
<command> --version
```

**Check**: `pnpm install -g` may fail if `~/.local/share/pnpm/bin` isn't in PATH. Use `npm install -g` as the default fallback — it installs to `~/.npm-global/bin/`.

### 3. Install the Hermes skill

Copy the bundled SKILL.md into Hermes:

```bash
cp -R /tmp/<repo>/skills/<name> ~/.hermes/skills/<name>
# or if root only:
mkdir -p ~/.hermes/skills/<name>
cp /tmp/<repo>/SKILL.md ~/.hermes/skills/<name>/SKILL.md
```

Clean up: `rm -rf /tmp/<repo>`

### 4. Install companion CLIs (if referenced)

The README or SKILL.md may reference companion tools. Install those too:

```bash
npm install -g <companion-package>
<companion> --version
```

### 5. Auth the CLI

Many CLI tools need OAuth or API key. Check and set up:

```bash
# Try auth status
<command> auth:status

# If OAuth device flow: run auth:login, give user the code + URL
# The CLI polls until the user authorizes in their browser

# If API key: export TOOL_API_KEY=your_key
```

OAuth device flow: the CLI outputs a short code and a verification URL. The user opens the URL in their browser, enters the code, and the CLI picks up the token automatically. No agent-side browser automation needed.

### 6. Verification chain

```bash
which <command>          # 1. binary exists
<command> --version      # 2. CLI responds
<command> auth:status    # 3. auth OK (or expected failure)
skill_view(name="<name>") # 4. skill loads
```

## Common CLI patterns

| Check | Command |
|-------|---------|
| Version | `<cmd> --version` |
| Help | `<cmd> --help` |
| List commands | `<cmd> --help \| grep -i '^  [a-z]'` |
| Auth status | `<cmd> auth:status` or `<cmd> whoami` |
| Login | `<cmd> auth:login` |
| Config check | `<cmd> doctor` or `<cmd> config` |

## What NOT to do

- Don't create a new SKILL.md from repo analysis when the repo already bundles one — copy it
- Don't write a skill for companion CLIs unless they have their own SKILL.md
- Don't block on browser auth — tell the user the code and let them handle it
- Don't forget to `rm -rf /tmp/<repo>` after copying
