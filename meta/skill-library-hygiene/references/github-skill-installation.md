# GitHub Skill Installation Patterns

## Common Confusions

### 1. CLI Tools vs Skills
Many GitHub repos with "skill" in the name are **npm CLI tools**, not Hermes skills.
- **skillui** (`amaancoderx/skillui`) → `npm install -g skillui` (CLI for design extraction)
- Check for `package.json` + `bin` field + no `SKILL.md` in root

### 2. Skills Inside Subdirectories
Some repos put skills under `.claude/skills/<name>/` (Claude Code format):
- **ui-ux-pro-max** (`nextlevelbuilder/ui-ux-pro-max-skill`) → skill at `.claude/skills/ui-ux-pro-max/SKILL.md`
- After cloning, symlink: `ln -s <repo>/.claude/skills/<name> ~/.hermes/skills/<name>`

### 3. Direct Skill Repos
Some repos ARE the skill (SKILL.md at root):
- Check `git ls-tree -r origin/main --name-only | grep SKILL.md`

## Quick Detection Checklist

| Signal | Likely Type | Action |
|--------|-------------|--------|
| `package.json` with `bin` field, no SKILL.md | npm CLI | `npm install -g <name>` |
| `.claude/skills/<name>/SKILL.md` | Claude Code skill | Symlink to `~/.hermes/skills/` |
| `SKILL.md` at repo root | Direct skill | Clone to `~/.hermes/skills/<name>` |
| `skill.json` at root | Portable skill manifest | Read for metadata, then check for SKILL.md |

## Installation Commands

```bash
# CLI tool
npm install -g skillui
# Optional: for ultra mode
npm install playwright && npx playwright install chromium

# Claude Code format skill
git clone https://github.com/owner/repo.git --depth=1
ln -s $(pwd)/repo/.claude/skills/skill-name ~/.hermes/skills/skill-name

# Direct skill repo
git clone https://github.com/owner/skill-name.git --depth=1 ~/.hermes/skills/skill-name
```

## Verification

After installation, verify with:
```bash
hermes skills list | grep <skill-name>
# or
skill_view name=<skill-name>
```