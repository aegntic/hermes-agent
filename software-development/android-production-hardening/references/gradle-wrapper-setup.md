# Gradle Wrapper Setup (Real JAR + Properties)

## Problem

`gradlew` + `gradle-wrapper.jar` must be real, valid files. Common failures:
- Empty/corrupt wrapper JAR → "Could not find or load main class org.gradle.wrapper.GradleWrapperMain"
- Missing `gradle-wrapper.properties` → wrapper can't download distribution
- Wrong JAR URL (e.g., from raw GitHub without release tag) → 404 or HTML page

## Correct Setup

### 1. `gradle/wrapper/gradle-wrapper.properties`

```properties
distributionBase=GRADLE_USER_HOME
distributionPath=wrapper/dists
distributionUrl=https\://services.gradle.org/distributions/gradle-8.7-bin.zip
networkTimeout=60000
validateDistributionUrl=true
zipStoreBase=GRADLE_USER_HOME
zipStorePath=wrapper/dists
```

### 2. `gradle/wrapper/gradle-wrapper.jar`

Download from official Gradle release (not raw GitHub main branch):

```bash
# From Gradle GitHub releases (replace version as needed)
curl -L -o gradle/wrapper/gradle-wrapper.jar \
  "https://github.com/gradle/gradle/raw/v8.7.0/gradle/wrapper/gradle-wrapper.jar"
```

Or use the Gradle distribution's included wrapper task (requires Gradle installed):

```bash
# If you have gradle on PATH
gradle wrapper --gradle-version 8.7 --no-daemon
```

### 3. `gradlew` script

Copy from Gradle release:

```bash
curl -L -o gradlew \
  "https://github.com/gradle/gradle/raw/v8.7.0/gradlew"
chmod +x gradlew
```

## Verification

```bash
# Should print Gradle version without downloading
./gradlew --version --no-daemon

# Should work offline after first run (distribution cached)
./gradlew --version --no-daemon --offline
```

## Common Pitfalls

| Symptom | Cause | Fix |
|---------|-------|-----|
| "Could not find or load main class" | Corrupt/empty JAR | Re-download from release tag URL |
| "Unknown host services.gradle.org" | No network + no cached dist | Run online once, then `--offline` works |
| "Gradle version X not found" | Wrong version in properties | Match `distributionUrl` to installed SDK needs (8.7 for AGP 8.3+) |
| Wrapper works but `gradle` command not found | Only wrapper installed | Use `./gradlew` always; don't rely on system `gradle` |

## In CI / Fresh Environments

```yaml
# GitHub Actions example
- name: Setup Gradle
  uses: gradle/actions/setup-gradle@v4
  with:
    gradle-version: 8.7
    # Wrapper validation happens automatically
```

## For This Project (Luxe Threshold)

```bash
# From project root
mkdir -p gradle/wrapper
curl -L -o gradle/wrapper/gradle-wrapper.properties \
  "https://raw.githubusercontent.com/gradle/gradle/v8.7.0/gradle/wrapper/gradle-wrapper.properties"
curl -L -o gradle/wrapper/gradle-wrapper.jar \
  "https://github.com/gradle/gradle/raw/v8.7.0/gradle/wrapper/gradle-wrapper.jar"
curl -L -o gradlew \
  "https://github.com/gradle/gradle/raw/v8.7.0/gradlew"
chmod +x gradlew
./gradlew --version --no-daemon  # Verify
```