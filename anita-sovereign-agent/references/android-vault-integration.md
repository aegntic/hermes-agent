# Android/Kotlin Vault Integration for AnitaCore

Matches the Core Loop: load context → inject → decideWithContext → validate → append memory.

## Key Call Site (LuxeThresholdApp.kt InquiriesScreen onProcess)
```kotlin
val clientCtx = vault.getClientContext(inq.from)
val inqMem = MemoryEntry(id="${inq.id}-inq", clientId=inq.from, type="inquiry", content=inq.text, timestamp=inq.date, tags=listOf("inquiry"))
vault.appendMemory(inq.from, inqMem)

val action = AnitaCore.decideWithContext(inq.text, clientCtx, useOnDevice)
// ... build json, validate = AnitaCore.enforceJson

val decMem = MemoryEntry(..., type="decision", content="${action.action}: ${action.reason}", handoffLevel=...)
vault.appendMemory(inq.from, decMem)
```

## Vault Extensions Added (EncryptedVault, DB v3)
- Tables: clients (id, name, email, preferences, sovereignty_level), client_memories (id, client_id, type, content, timestamp, tags, handoff_level)
- getOrCreateClient(email): Client (auto-creates with sovereignty "full")
- appendMemory(clientId, MemoryEntry)
- getMemoriesForClient(clientId, limit): List<MemoryEntry>
- getClientContext(clientIdOrEmail): String   // "Client Name <email>, sovereignty=full.\nRecent vault memories:\n- [...]"
- onUpgrade drops + recreates for demo (reseed via inquiries)

## Domain Models (domain/AnitaAction.kt)
Client(id, name, email, preferences: String="{}", sovereigntyLevel="full")
MemoryEntry(id, clientId, type, content, timestamp, tags, handoffLevel)

## AnitaCore
- ANITA_PROMPT references "Anita Simpson, the sovereign agent for Insidher"
- injectMemoryContext(clientContext, inquiry) builds full prompt
- decideWithContext(inquiry, clientContext="", useOnDevice=false)
- OnDeviceAnita.inferWithContext(inquiry, clientContext) kept as stub
- AnitaSchema (strict JSON with sovereignty_handoff)

## Notes
- Link all to Client (use inquiry.from as email key for demo)
- Record both pre-decide (inquiry) and post (decision) memories
- Context string is injected for "memory-aware" but stub logic remains rule-based until real LLM
- Toggle useOnDevice from MainApp topbar

This is the minimal working pattern per the skill's Core Loop + insidher-client-memory.