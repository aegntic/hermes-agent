# Miner Skill — Autonomous Monetisation Pipeline

**Purpose**: Crawl approved surfaces, chunk content intelligently, embed it, and maintain a living inventory of your intellectual output.

**Version**: 0.1.0
**Status**: Core

## Configuration

Reads from `~/.hermes/monetisation-config.json`:
- `my_work`: list of approved top-level directories
- `not_my_work`: directories to completely ignore
- `never_publish`: categories that must always require human review

## How it works

1. Walks only directories listed in `my_work`
2. Skips anything in `not_my_work` or matching ignore patterns
3. Chunks files by logical sections (not arbitrary token windows)
4. Generates embeddings using local model
5. Stores in LanceDB at `~/.hermes/ip-vault/`
6. Outputs `~/.hermes/inventory.csv` with rich metadata

## Ignore Patterns (hardcoded for safety)

- node_modules, .git, .next, dist, build, __pycache__
- .env, *.key, *.pem, secrets, credentials
- Any path containing "client", "apacai", "hackathon" (from your rules)
- Binary files and very large files (>2MB)

## Output

- Vector store: `~/.hermes/ip-vault/`
- Human-readable inventory: `~/.hermes/inventory.csv`
- Run log: `~/.hermes/miner-runs.log`