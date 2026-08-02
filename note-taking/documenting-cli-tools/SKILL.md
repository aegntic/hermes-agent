---
name: documenting-cli-tools
description: Document CLI tools in vault wiki with shell aliases.
created: 2026-07-31
tags: [obsidian, cli, documentation, wiki]
---

# Pattern: Documenting CLI Tools in Vault Wiki

When exploring a new CLI tool (especially from GitHub), capture it in the vault wiki for future reference.

## Steps

1. **Clone & explore** the repo locally
2. **Build & test** to verify it works
3. **Install globally** (npm link, cargo install, etc.)
4. **Create wiki page** at `wiki/<tool-name>.md` with:
   - Frontmatter: type, slug, title, created, updated, sources, tags
   - Overview (repo, version, license, package manager)
   - Architecture diagram (directory structure)
   - Key features table
   - CLI commands reference
   - Build/test commands
   - Binaries installed
   - Related wiki links
5. **Link from index** (`wiki/index.md`) under Entities
6. **Add shell aliases** for quick access (see below)

## Wiki Page Template

```markdown
---
type: tool
slug: <tool-name>
title: <Tool Name>
created: YYYY-MM-DD
updated: YYYY-MM-DD
sources:
  - https://github.com/<owner>/<repo>
tags: [<tag1>, <tag2>]
---

# <Tool Name>

<One-line description>

## Overview

- **Repository**: <url>
- **Version**: <version>
- **License**: <license>
- **Package Manager**: <npm/cargo/pip/etc.>
- **Runtime**: <Node ≥X, Rust, Python, etc.>

## Architecture

```
<directory tree>
```

## Key Features

| Feature | Implementation |
|---------|----------------|
| <feature> | <details> |

## CLI Commands

`<command>` - <description>

## Build & Test

```bash
<build command>
<test command>
```

## Binaries

- `<bin-name>` → `<entry-point>`

## Related

- [[<related-page>]]
- [[Cognitive OS v3.0]]
```

## Shell Aliases Pattern

Add to both shell configs for consistent `omni`-style prefixes:

**Bash** (`~/.bashrc`):
```bash
alias omni="<main-bin>"
alias omni-<sub>="<sub-bin>"
```

**Nushell** (`~/.config/nushell/aliases.nu`):
```nu
alias omni = <main-bin>
alias omni-<sub> = <sub-bin>
```

Note: Aliases only load in **interactive** shells. Test with `bash -i -c 'omni --version'` or `nu -c "source ~/.config/nushell/aliases.nu; omni --version"`.

## Example: codex-multi-auth

Created `wiki/codex-multi-auth.md` with full structure, linked from `wiki/index.md`, added 4 `omni*` aliases in both shells.