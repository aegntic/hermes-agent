---
name: memsearch
description: Semantic vector search for AI agents — search by meaning, not keywords. Zilliz-backed.
version: 1.0.0
category: research
---

# Memsearch — Semantic Memory Search

Cross-platform semantic memory for AI coding agents. Built by Zilliz (Milvus vector DB team).

## Install

```bash
pip install memsearch
```

For Claude Code plugin integration:
```bash
# See https://zilliztech.github.io/memsearch/platforms/claude-code/
```

## What It Does

Memsearch provides semantic (meaning-based) search over documents, code, and conversation history using vector embeddings. Unlike keyword search, it finds conceptually similar content even when exact words don't match.

## Key Use Cases

1. **Evidence search** — search wallet behavior patterns by description ("wallets that dump before price collapse") rather than exact field matches
2. **Code search** — find code by what it does, not just function names
3. **Conversation recall** — retrieve past discussions by topic similarity
4. **Knowledge base** — build searchable index of documentation, skills, research

## Usage Patterns

### Indexing documents
```python
from memsearch import MemSearch

ms = MemSearch()
ms.add_document("path/to/file.md")
ms.add_document("path/to/evidence.jsonl")
```

### Semantic search
```python
results = ms.search("wallet behavior patterns suggesting insider trading")
for r in results:
    print(f"{r['score']:.2f} — {r['content'][:100]}")
```

### CLI usage
```bash
memsearch index /path/to/documents
memsearch search "insider wallet patterns"
```

## Integration Points for Hermes

- Replace JSONL-based wallet evidence lookup with semantic search
- Index all Hermes skills for "find the skill that handles X" queries
- Build knowledge base from research sessions

## Links

- Repo: https://github.com/zilliztech/memsearch
- Local: /home/ae/AE/01_Laboratory/vendor-tools/memsearch
- Skills dir: /home/ae/.hermes/skills/research/memsearch/SKILL.md https://github.com/zilliztech/memsearch
- Docs: https://zilliztech.github.io/memsearch/
- PyPI: https://pypi.org/project/memsearch/
