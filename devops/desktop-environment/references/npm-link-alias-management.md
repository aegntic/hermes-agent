# npm link + Shell Alias Management Pattern

Discovered when installing `codex-multi-auth` locally and making it globally available with `omni*` aliases.

## Problem

Local npm package needs to be globally accessible via custom aliases without conflicting with existing binaries.

## Solution

### 1. Link the package globally

```bash
cd /path/to/package
npm link
```

This creates symlinks in `~/.npm-global/bin/` for all `bin` entries in package.json.

### 2. Override/shadow existing binary names

If you need a shorter name that conflicts with an existing tool (e.g., `omni` → `omniroute`):

```bash
# Remove the conflicting symlink first
rm -f ~/.npm-global/bin/omni

# Create your own symlink to your preferred binary
ln -sf ~/.npm-global/bin/codex-multi-auth ~/.npm-global/bin/omni
```

### 3. Add shell aliases for sub-commands

**Bash** (`~/.bashrc`):
```bash
alias omni-codex="codex-multi-auth-codex"
alias omni-m="mcodex"
alias omni-launcher="codex-multi-auth-app-launcher"
```

**Nushell** (`~/.config/nushell/aliases.nu`):
```nu
alias omni-codex = codex-multi-auth-codex
alias omni-m = mcodex
alias omni-launcher = codex-multi-auth-app-launcher
```

Note: Nushell aliases require `source ~/.config/nushell/aliases.nu` in each session (or add to `config.nu`). Bash aliases only load in interactive shells.

### 4. Verify

```bash
# Bash
bash -i -c 'omni --version'

# Nushell
nu -c "source ~/.config/nushell/aliases.nu; omni-codex --help"
```

## Key Points

- `npm link` only creates bin entries from package.json — custom names need manual symlinks
- Symlink with `ln -sf` to allow atomic replacement
- Aliases in bash only work in interactive shells; use `bash -i -c` for testing
- Nushell requires explicit `source` of aliases file
- Binary conflicts resolved by manual symlink precedence in `~/.npm-global/bin/` management