---
name: "obsidian-vault-indexer"
description: "Index, classify, tag, color-code, and de-duplicate digital artifacts across directories into a searchable Obsidian vault with adaptive learning. Use when scanning projects, organizing vaults, building knowledge graphs, discovering duplicates, or running obsidian-index CLI commands."
---

# Obsidian Vault Indexer

## What This Skill Does

A local, autonomous sub-agent that indexes, classifies, tags, colors, and labels every piece of digital work (projects, images, videos, AI chats, CLI tools, agents, plugins, etc.) and builds a refined Obsidian vault where overlaps and concepts are highlighted while the noise of duplicated files is filtered out.

Integrated with ReasoningBank for adaptive learning -- the classifier improves over time by learning from correction patterns.

## Prerequisites

- Python 3.11+
- SQLite3 (built-in)
- The indexer package at `~/AE/03_Vault/obsidian-indexer/`

## Quick Start

```bash
# Index the Obsidian vault (read-only)
cd ~/AE/03_Vault/obsidian-indexer
python3 -m src.cli index ~/ObsidianVault

# Index with write-back to vault (creates notes, .meta files)
python3 -m src.cli index ~/ObsidianVault ~/AE --write

# Search the index
python3 -m src.cli search "machine learning"

# Search by tag
python3 -m src.cli tag auth

# View statistics and ReasoningBank metrics
python3 -m src.cli stats

# Configure
python3 -m src.cli config --init
```

## Architecture

### Core Modules

| Module | Purpose |
|--------|---------|
| `src/indexer.py` | Main orchestrator: discovery, classification, persistence |
| `src/classifiers/rule_based.py` | Deterministic classification by extension, path, content |
| `src/classifiers/tag_engine.py` | Tag normalization, merging, color assignment, learning |
| `src/parsers/file_parser.py` | Content extraction, hashing, frontmatter parsing |
| `src/persistence/database.py` | SQLite schema with FTS5 full-text search |
| `src/reasoningbank/learning.py` | Adaptive learning: experiences, patterns, strategies |
| `src/sync/obsidian_sync.py` | Vault note generation, .meta file writing, MOC updates |
| `src/cli.py` | CLI interface: index, search, tag, stats, config |

### Color Coding

| Category | Color | Hex |
|----------|-------|-----|
| Code | DodgerBlue | `#1E90FF` |
| Media | LimeGreen | `#32CD32` |
| Notes/Docs | DarkOrange | `#FF8C00` |
| Projects | BlueViolet | `#8A2BE2` |
| Tools/Plugins | OrangeRed | `#FF4500` |
| Chats | DarkTurquoise | `#00CED1` |
| Config | GoldenRod | `#DAA520` |
| Data | LightSeaGreen | `#20B2AA` |
| Archived | DimGray | `#696969` |

### ReasoningBank Learning

The indexer learns from every classification decision:
- **Experiences**: Each file classification is recorded
- **Patterns**: When corrections are applied, patterns are extracted
- **Strategies**: Classification approaches are scored over time
- **Export**: Insights are written to `ObsidianVault/System/reasoningbank/`

### Database Schema

Two main tables: `projects` and `files`, plus `shared_files` for dedup tracking and `dedup_log` for audit. FTS5 virtual tables enable full-text search.

## Typical Workflows

### Full Index Scan
```bash
# Dry run (read-only, no vault writes)
python3 -m src.cli index ~/ObsidianVault ~/AE --verbose

# Full run with vault sync
python3 -m src.cli index ~/ObsidianVault ~/AE --write
```

### Targeted Search
```bash
# Find all AI-related projects
python3 -m src.cli search "ai agent llm"

# Find everything tagged with crypto
python3 -m src.cli tag crypto
```

### Configuration
```bash
# Show current config
python3 -m src.cli config --show

# Initialize with custom roots
python3 -m src.cli config --init --roots ~/Projects ~/Documents
```

## Integration Points

- **ObsidianVault**: Project notes in `Projects/`, MOCs in `MOC/`, .meta files alongside source files
- **ReasoningBank**: Learning data in `~/.local/reasoningbank.db`, insights exported to `ObsidianVault/System/reasoningbank/`
- **Droid Integration**: Use the `obsidian-vault-indexer-tagger` droid for autonomous scheduled indexing
- **Agentic Jujutsu**: Version-controlled trajectories with quantum-resistant integrity (`src/reasoning-bridge.js`)

## Agentic Jujutsu Integration

The project includes a Node.js bridge that connects the Python ReasoningBank with agentic-jujutsu's trajectory-based learning:

```bash
# Run the bridge self-test
cd ~/AE/03_Vault/obsidian-indexer
node src/reasoning-bridge.js

# Use in code
const { ObsidianReasoningBridge, VaultAgentCoordinator } = require('./src/reasoning-bridge');

const bridge = new ObsidianReasoningBridge();

// Start a tracked indexing session
const id = bridge.startIndexingTrajectory('Index ObsidianVault', { root: '/home/ae/ObsidianVault' });

// Record decisions
bridge.recordClassification(id, '/path/file.py', { type: 'code', tags: ['python'] });

// Finalize with stats
bridge.finalizeTrajectory(id, { projects: 1, files: 81, duplicates: 0 });

// Get AI suggestions for next run
const suggestion = bridge.getIndexingSuggestion('/home/ae/ObsidianVault');

// Quantum-resistant integrity monitoring
bridge.fingerprintVault();
bridge.verifyVaultFingerprints();
```

### Multi-Agent Coordination

```javascript
const { VaultAgentCoordinator } = require('./src/reasoning-bridge');
const coord = new VaultAgentCoordinator();

coord.registerAgent('indexer', 'classifier');
coord.registerAgent('deduper', 'deduplication');
coord.registerAgent('syncer', 'vault-sync');

const task = coord.assignTask('indexer', 'Index ObsidianVault');
coord.completeTask('indexer', 'Index ObsidianVault', true, '81 files indexed');
console.log(coord.getMetrics());
```

### Quantum-Resistant Integrity

SHA3-512 fingerprints protect vault system files. Baselines are stored at `ObsidianVault/System/reasoningbank/.integrity.json`.
