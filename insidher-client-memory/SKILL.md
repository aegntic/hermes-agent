---
name: insidher-client-memory
description: "Client memory system for Insidher: encrypted client profiles, preference tracking, conversation history, and sovereign memory vault operations. Extends EncryptedVault with Client and MemoryEntry models. Use when building or extending Who Remembers tab, client CRUD, or Anita's memory access."
version: 0.1.0
tags: [insidher, memory, vault, client, android, sqlcipher]
related_skills: [android-dev-workflow, ce-agent-native-architecture]
---

# Insidher Client Memory

## Core Models
- Client: id, name, email, preferences (Map), sovereignty_level, last_contact.
- MemoryEntry: id, client_id, type (inquiry|decision|note), content, timestamp, tags, handoff_level.

## Vault Extensions (to implement)
- registerClient(Client)
- getAllClients(): List<Client>
- getClient(id): Client?
- appendMemory(clientId, MemoryEntry)
- getMemoriesForClient(clientId, limit): List<MemoryEntry>
- searchMemories(query): List<MemoryEntry>

## Agent-Native Usage
Anita agent uses these as tools: retrieve client context before decide(), store outcome after action. All encrypted via SQLCipher + Keystore.

## Patterns
- Always link inquiries/memories to a Client.
- Default sovereignty_level = "full" for new clients.
- Preferences store as JSON in vault for quick injection into prompts.

## Implementation Notes
Extend EncryptedVault.kt with new tables: clients, client_memories.
Update domain with data classes.
Provide CRUD composables for Who Remembers.
Hook into Anita loop for context loading.