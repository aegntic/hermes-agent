---
name: "obsidian-reasoning-sync"
description: "Bridge ReasoningBank adaptive learning with Obsidian vault knowledge management. Syncs learned patterns, strategies, and experiences between the indexer's ReasoningBank and vault markdown notes. Use when syncing learning data, reviewing AI learning metrics, or exporting ReasoningBank insights to the vault."
---

# Obsidian ReasoningBank Sync

## What This Skill Does

Bridges the ReasoningBank adaptive learning system with the Obsidian vault, enabling:
- Export of learned patterns, strategies, and experiences as vault notes
- Import of vault knowledge into the learning system
- Cross-session learning persistence
- Learning metrics dashboards in the vault

## Prerequisites

- The obsidian-indexer package at `~/AE/03_Vault/obsidian-indexer/`
- Active ReasoningBank database at `~/.local/reasoningbank.db`
- Obsidian vault at `~/ObsidianVault/`

## Quick Start

```python
from src.reasoningbank.learning import ReasoningBank
from src.config import DEFAULT_VAULT_PATH

rb = ReasoningBank(
    db_path=Path.home() / ".local" / "reasoningbank.db",
    vault_path=DEFAULT_VAULT_PATH
)

# Export all learning data to vault
rb.export_to_vault()

# Check metrics
metrics = rb.get_metrics()
print(f"Experiences: {metrics['total_experiences']}")
print(f"Patterns: {metrics['patterns_learned']}")
```

## Vault Structure

After sync, the vault gains these notes:

```
ObsidianVault/System/reasoningbank/
├── patterns.md      # Learned classification patterns
├── strategies.md    # Strategy scores and usage
└── metrics.md       # Learning effectiveness metrics
```

## Core Operations

### Record an Experience
```python
rb.record_sync({
    "task": "file_classification",
    "input": {"path": "/foo/bar.py", "extension": ".py"},
    "prediction": {"type": "code", "tags": ["python"], "confidence": 0.9},
    "correction": {"type": "code", "tags": ["python", "ml"]},  # user correction
})
```

### Query Patterns
```python
patterns = rb.get_patterns(min_confidence=0.7)
for p in patterns:
    print(f"{p['name']}: confidence={p['confidence']}, count={p['occurrence_count']}")
```

### Strategy Tracking
```python
# Record strategy outcome
rb.record_strategy_outcome("project_classification", "rule_based", success=True)

# Get best strategy
strategy = rb.get_strategy("file_classification")
```

## CLI Usage

```bash
cd ~/AE/03_Vault/obsidian-indexer

# Export ReasoningBank data to vault
python3 -c "from src.reasoningbank.learning import ReasoningBank; \
  from pathlib import Path; \
  rb = ReasoningBank(Path.home() / '.local/reasoningbank.db', Path.home() / 'ObsidianVault'); \
  rb.export_to_vault(); \
  print('Synced:', rb.get_metrics())"

# View metrics
python3 -m src.cli stats
```

## Integration with Indexer

The ReasoningBank is automatically used during indexing:
1. Each file classification is recorded as an experience
2. Learned patterns are checked before classification
3. Corrections improve future classifications
4. Strategy scores guide approach selection

The sync skill ensures vault notes stay current with learning progress.
