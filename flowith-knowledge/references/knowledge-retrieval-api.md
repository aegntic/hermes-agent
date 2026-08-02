# Flowith Knowledge Retrieval API Notes

**Endpoint:** `POST https://edge.flowith.net/external/use/seek-knowledge/seek`

**Key Response Tags (streaming):**
- `searching`: Progress indicator
- `seeds`: Array of knowledge units (`id`, `content`, `source_title`, `nip`)
- `final`: Complete synthesized response

**Rate Limit:** 12 RPM

**Important:** The API returns both raw seeds and a final synthesized answer. For artifact extraction, prioritize the `seeds` array.