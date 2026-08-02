---
name: flowith-knowledge
description: Query Flowith Knowledge Garden via the official Knowledge Retrieval API. Supports streaming and non-streaming, seed extraction, and artifact retrieval.
---

# Flowith Knowledge Skill

This skill allows Hermes to query your personal Flowith Knowledge Garden using the provided API key.

## Configuration

Add your Flowith key to the environment:

```bash
export FLOWITH_API_KEY="flo_..."
```

Or store it in `~/.hermes/config.yaml` under `flowith.api_key`.

## Core Functions

### `query_knowledge`

Main function for retrieving knowledge.

**Parameters:**
- `messages`: List of conversation messages
- `kb_list`: Optional list of knowledge base IDs
- `model`: Model to use (default: gpt-4.1-mini)
- `stream`: Whether to stream (default: False)

### `query_knowledge_stream`

Streaming version that yields chunks.

### `extract_artifacts`

Primary recommended function. Designed specifically to surface and structure all previous artifacts, projects, flows, generated content, and notes from the Knowledge Garden. Use this when the goal is comprehensive extraction rather than ad-hoc querying.

## Usage Examples

```python
from flowith_knowledge import query_knowledge, extract_artifacts

# Basic query
result = query_knowledge(
    messages=[{"role": "user", "content": "What are my notes on agent memory architectures?"}]
)

# Extract all previous artifacts
artifacts = extract_artifacts(
    query="all my previous projects, flows, and generated content",
    limit=50
)
```