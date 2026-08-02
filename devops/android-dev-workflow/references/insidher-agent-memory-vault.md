# Insidher Agent-Native Memory Vault Pattern

## Session Context
Continuation of Insidher (ex-Luxe) Android Compose + SQLCipher app. Rebrand complete; this phase added client memory system and turned "Luxe" decision logic into memory-aware Anita sovereign agent per ce-agent-native principles.

## Core Models (domain/AnitaAction.kt)
```kotlin
data class Client(
    val id: String, val name: String, val email: String,
    val preferences: String = "{}",  // string in DB
    val sovereigntyLevel: String = "full", val lastContact: String = ""
)

data class MemoryEntry(
    val id: String, val clientId: String, val type: String, // inquiry|decision|note
    val content: String, val timestamp: String,
    val tags: List<String> = emptyList(), val handoffLevel: String = "ai"
)
```

## Vault Extensions (data/EncryptedVault.kt)
Tables: clients, client_memories.

Key methods:
- getOrCreateClient(email)
- appendMemory(clientId, entry)
- getMemoriesForClient(clientId, limit)
- getClientContext(clientIdOrEmail): String for prompt injection

Preferences kept as String in DB.

## AnitaCore (core/AnitaCore.kt)
- decideWithContext(inquiry, clientContext, useOnDevice)
- injectMemoryContext builds full prompt + vault memories.
- OnDeviceAnita stub.
- enforceJson for schema.

## Wiring
- InquiriesScreen (Who Remembers): clients + add, Ask Anita passes clientEmail; appends inquiry memory + decision memory.
- AnitaScreen: interactive chat calling decideWithContext(ctx).
- Main app: clients state, load/seeding, handlers for append + decide.
- Schedule: vault logs/signals.

## Build Cycle
./gradlew assembleDebug
adb install -r ...
adb shell screencap ... && adb pull /tmp/insidher-who-remembers.png

## Key Lessons
- Route everything through clientEmail for context/memory.
- Append on both sides of decide.
- Domain and vault must match on Client.
- Delegation + terminal for rapid iteration.
- ce-agent-native parity via UI + agent paths on local encrypted vault.
