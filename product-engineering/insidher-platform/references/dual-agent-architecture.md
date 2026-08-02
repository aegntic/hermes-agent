# Dual-Agent Architecture — Invariant Pattern

## Core Invariant

| Surface | Name | Audience | Purpose |
|---------|------|----------|---------|
| **Client-facing** | *Custom receptionist* | Clients / inbound | Intake, scheduling, boundaries, elegant replies |
| **Owner-facing** | **Anita** | Owner only | Memory, drafts, coordination, strategy, vault |

**Hard rule**: Never merge threads, nav labels, or data models. Client messages and Anita chat are separate surfaces forever.

---

## Implementation Checklist

### Navigation
- [ ] Separate tabs/screens for each agent
- [ ] Distinct visual identity (color, typography, icon)
- [ ] No shared message list or thread view

### Data Models
- [ ] `Client` → `Inquiry` (client-facing)
- [ ] `AnitaThread` → `AnitaMessage` (owner-facing)
- [ ] No FK between `Inquiry` and `AnitaMessage`
- [ ] `Inquiry.clientId` FK → `Client.id`
- [ ] `AnitaThread.ownerId` FK → `User.id`

### UI Copy Rules
- [ ] Client-facing: "Reply to client", "Send to [Name]"
- [ ] Owner-facing: "Ask Anita", "Anita suggests..."
- [ ] Never: "Send message" (ambiguous)

### State Separation
- [ ] `Inquiry` status: `new` | `drafted` | `sent` | `archived`
- [ ] `AnitaMessage` role: `user` | `anita`
- [ ] No shared "unread" counter across surfaces

---

## Code Locations

| Surface | Screen/Component | Key Files |
|---------|------------------|-----------|
| **Client-facing** | `ClientsScreen` / `InquiriesScreen` | `ui/screens/ClientsScreen.kt`, `ui/screens/InquiriesScreen.kt` |
| **Owner-facing** | `AnitaScreen` | `ui/screens/AnitaScreen.kt` |
| **Shared core** | `AnitaCore` | `core/AnitaCore.kt` |
| **Vault** | `EncryptedVault` | `data/EncryptedVault.kt` |

---

## Android Implementation (Compose)

```kotlin
// MainApp.kt - Tab separation
val tabs = listOf(
    TabItem("Who Remembers", Icons.Default.People, ClientsScreen::class),
    TabItem("Anita", Icons.Default.Psychology, AnitaScreen::class),
    TabItem("Schedule", Icons.Default.Calendar, ScheduleScreen::class),
)

// ClientsScreen.kt - Client-facing inquiries
@Composable
fun ClientsScreen(...) {
    Column {
        Text("Who Remembers", style = headlineSmall)
        Text("Client text messages • one-tap auto reply", style = bodySmall, color = TextSecondary)
        // Inquiry list with "Generate reply to client" button
    }
}

// AnitaScreen.kt - Owner-facing chat
@Composable
fun AnitaScreen(...) {
    Column {
        Text("Anita Simpson", style = headlineSmall)
        Text("Direct chat with your sovereign agent • separate from client messages", style = bodySmall, color = TextSecondary)
        // Chat history with AnitaMessage bubbles
    }
}
```

## Web Implementation (Next.js)

```tsx
// landing/src/app/page.tsx - Separate sections
export default function LandingPage() {
  return (
    <main>
      <section className={styles.hero}>
        <h1>Private Receptionist.<br/>Sovereign Assistant.</h1>
        <p>Clients meet your custom front desk. You work with <strong>Anita</strong> — who remembers everything, drafts with care, and never confuses the two rooms.</p>
      </section>
      <section className={styles.features}>
        <article className={styles.card}>
          <h3>Custom Receptionist</h3>
          <p>Name, tone, hours, boundaries — your clients see a front desk that feels like you.</        </article>
        <article className={styles.card}>
          <h3>Anita — Your PA</h3>
          <p>Separate chat for you. Drafts replies, recalls context, protects your calendar.</p>
        </article>
      </section>
    </main>
  )
}
```

## Anti-Patterns (Never Do)

| Anti-Pattern | Why It Breaks |
|--------------|---------------|
| Single "Messages" tab mixing client + Anita | User can't distinguish inbound client text from Anita's suggestion |
| Shared `Message` model with `type: 'client' | 'anita'` | Queries leak; Anita's drafts appear in client view |
| Anita replies directly in client thread | Client sees internal reasoning / boundary enforcement |
| "Send" button without context | Owner doesn't know if sending to client or Anita |

## Verification Test

```kotlin
// Test: Zero cross-contamination
@Test
fun `client inquiry never appears in Anita chat`() {
    val client = createClient("Jane Doe", "+15551234567")
    val inquiry = vault.storeInquiry(Inquiry(from = client.phone, text = "Hello"))
    
    val anitaThreads = vault.getAnitaThreads()
    val clientInquiries = vault.getInquiriesForClient(client.id)
    
    assertEquals(1, clientInquiries.size)
    assertTrue(anitaThreads.none { it.messages.any { it.content == "Hello" } })
}
```