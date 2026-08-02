# Kotlin + JUnit 5 + runBlocking

## Pitfall

```kotlin
@Test
fun `name`() = runBlocking {
    assertThat(x).isTrue()  // returns AbstractAssert → non-Unit
}
```

JUnit 5 discovers only methods that return `void` / Kotlin `Unit`. Expression-body tests with `= runBlocking { ... }` often return AssertJ (or other) types and are **silently skipped**. Gradle still reports BUILD SUCCESSFUL.

## Fix

```kotlin
@Test
fun `name`() {
    runBlocking {
        assertThat(x).isTrue()
    }
}
```

## Verify suite size

```bash
./gradlew :core:test --rerun-tasks
# sum tests= from build/test-results/test/TEST-*.xml
```

If reported test count is far below `@Test` methods in sources, check for this pattern first.
