---
name: android-dev-workflow
description: "Android development workflow with agy (Gemini CLI) — from scaffold to emulator test. Covers one-shot multi-file generation, SDK setup, headless emulator, build/install, screenshot capture, and SQLCipher/Compose debugging patterns."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [android, agy, gemini, compose, emulator, sqlcipher, debugging]
    related_skills: [antigravity-cli, upgrade-hermes-agent-pipx]
---

# Android Development with `agy` (Gemini) + Hermes

End-to-end workflow: prompt → multi-file Kotlin Compose app → SDK → headless emulator → APK install → screenshot verification → debug logs.

## When to Use

- Generating complete Android front-ends (auth flows, screens, navigation, vault)
- Testing on headless emulator in CI or local background
- Debugging Compose + SQLCipher + Keystore timing issues
- Iterating fast with `agy --print` one-shots

## Prerequisites

- `agy` binary on PATH (`command -v agy`)
- Android SDK at `/home/ae/android-sdk` (or set `ANDROID_SDK_ROOT`)
- Gradle project with `local.properties` pointing to SDK

## Reference Files

- `references/insidher-native-sms-agent.md` — Complete native SMS agent implementation pattern for Insidher (per-client isolation, deposit handling, AnitaCore auto-draft, SQLCipher vault tables)
- `references/brik-pro-build-patterns.md` — Brik Pro architecture patterns (local-first, tool/asset separation, controller system)
- `references/brik-space-architecture.md` — brik.space reference analysis (dual-agent, controller system, IndexedDB, git-style versioning)
- `references/brik-pro-live-sync-and-git-dag.md` — Live sync + DAG version history patterns
- `references/insidher-landing-page-waitlist.md` — Next.js 14 landing page with waitlist API (phone-first form, JSON file DB, duplicate prevention, stats endpoint)
- `references/insidher-phone-first-auth.md` — Phone-first signup pattern (name + phone required, email optional toggle, synthetic email fallback)

## Core Workflow

### 1. Generate with `agy` (one-shot)

```bash
agy -p "
Build a complete Jetpack Compose Android app front-end for [app name].
Current codebase has: [list existing files].
Need to build ALL screens for full auth flow:
1. Splash/Loading screen
2. Onboarding/Welcome screen
3. Login/Sign in screen
4. Sign up/Register screen
5. Forgot password / Reset password screen
6. Privacy Policy screen
7. Terms of Service screen
8. Settings/Profile screen
9. Logout confirmation
10. Main app shell with bottom nav (already exists)

Use existing theme (dark: 0xFF0C0C0E bg, 0xFFE8D9C0 primary, 0xFF1A1A1F surface).
Follow existing patterns: GlassCard component, LuxeThresholdApp structure, Material3.
Use existing EncryptedVault for secure storage.
Output: complete Kotlin Compose files for each new screen, updated LuxeThresholdApp with navigation graph, and any new components/state management needed. Keep it minimal - no over-engineering. Reuse existing patterns. One file per screen.
" --model "Gemini 3.5 Pro (High)" --print-timeout 20m
```

**Key flags**:
- `--model "Gemini 3.5 Pro (High)"` — best for large multi-file output
- `--print-timeout 20m` — default 5m too short for 10+ files
- Output is plain text — parse stdout directly

### 2. SDK Setup (run once)

```bash
# Install cmdline-tools
cd /home/ae/android-sdk &&
  wget -q https://dl.google.com/android/repository/commandlinetools-linux-11076708_latest.zip -O cmdline-tools.zip &&
  unzip -q cmdline-tools.zip -d cmdline-tools &&
  mv cmdline-tools/cmdline-tools cmdline-tools/latest &&
  rm cmdline-tools.zip

# Accept licenses
yes | /home/ae/android-sdk/cmdline-tools/latest/bin/sdkmanager --licenses

# Install platform + build-tools + system image (google_apis x86_64, NOT google_apis_playstore)
/home/ae/android-sdk/cmdline-tools/latest/bin/sdkmanager \
  "platforms;android-34" \
  "build-tools;34.0.0" \
  "system-images;android-34;google_apis;x86_64"

# Create AVD
/home/ae/android-sdk/cmdline-tools/latest/bin/avdmanager create avd \
  -n luxe-test \
  -k "system-images;android-34;google_apis;x86_64" \
  --device "pixel"

# Set SDK path in project
echo "sdk.dir=/home/ae/android-sdk" > local.properties
```

### 3. Build & Install

```bash
./gradlew assembleDebug
/home/ae/android-sdk/platform-tools/adb install -r app/build/outputs/apk/debug/app-debug.apk
```

### 4. Run Emulator

**Headless (background, for automation/CI):**
```bash
ANDROID_SDK_ROOT=/home/ae/android-sdk \
  /home/ae/android-sdk/emulator/emulator \
  -avd luxe-test \
  -no-window \
  -gpu swiftshader_indirect &

# Wait for boot
/home/ae/android-sdk/platform-tools/adb wait-for-device shell \
  'while [[ -z $(getprop sys.boot_completed) ]]; do sleep 1; done'
echo "Boot complete"
```

**Visible desktop window (user-requested for observation + manual test):**
Kill prior headless instance first, start **without** `-no-window`, activate with wmctrl, verify with `computer_use`, leave running.

See `references/visible-emulator-linux-testing.md` (includes exact kill/start/wait/launch/capture/leave sequence that produced a detected "Android Emulator - luxe-test:5554" window via computer_use).

Update "When to Use" and prompts when user says "see the app on my local linux machine", "use computer use to check its working", or "leave it open so i can test".

### 5. Launch App & Capture Screenshot

```bash
/home/ae/android-sdk/platform-tools/adb shell am start -n com.thresholdinc.luxe/.MainActivity
/home/ae/android-sdk/platform-tools/adb exec-out screencap -p > /tmp/luxe-screenshot.png
```

### 6. Debug Logs

```bash
# Filter by package PID
PID=$(/home/ae/android-sdk/platform-tools/adb shell ps | grep threshold | awk '{print $2}')
/home/ae/android-sdk/platform-tools/adb logcat -d --pid=$PID

# Or grep for specific tags
/home/ae/android-sdk/platform-tools/adb logcat -d --pid=$PID | grep -iE "luxe|splash|onboard|login|error|exception"
```

## Debugging Patterns (Session Lessons)

### Splash/LaunchedEffect + SQLCipher Hang

**Symptom**: App shows splash, never transitions. Logs stop at `LaunchedEffect started`.

**Cause**: `vault.getConfig()` → `SQLiteOpenHelper.getWritableDatabase()` blocks on first run (SQLCipher native lib load + Keystore key generation).

**Fix**: Wrap in try/catch, add fallback timeout:

```kotlin
LaunchedEffect(Unit) {
    alphaAnim.animateTo(1f, tween(1200))
    
    // Primary check
    val activeUser = try { vault.getConfig("active_user") } catch (e: Exception) { null }
    onNavigateNext(activeUser != null)
    
    // Fallback: force transition after 3s
    delay(3000)
    val activeUser2 = try { vault.getConfig("active_user") } catch (e: Exception) { null }
    if (activeUser2 == null) onNavigateNext(false)
}
```

### Log Tagging for Visibility

Add `android.util.Log` calls in Compose effects:

```kotlin
import android.util.Log

LaunchedEffect(Unit) {
    Log.d("LuxeSplash", "LaunchedEffect started")
    val result = try {
        Log.d("LuxeSplash", "Calling vault.getConfig")
        val r = vault.getConfig("active_user")
        Log.d("LuxeSplash", "vault.getConfig returned: $r")
        r
    } catch (e: Exception) {
        Log.e("LuxeSplash", "Error getting config", e)
        null
    }
    Log.d("LuxeSplash", "Calling onNavigateNext with: ${result != null}")
    onNavigateNext(result != null)
}
```

Then filter: `adb logcat -d | grep LuxeSplash`

### Emulator GPU Mode

- `-gpu swiftshader_indirect` — software rendering, works headless
- `-gpu host` — requires host GPU, use for visible window
- `-no-window` — truly headless (no VNC needed)

### AVD System Image Choice

| Image | Play Store | Size | Notes |
|-------|------------|------|-------|
| `google_apis` | ❌ | Smaller | Use for headless testing |
| `google_apis_playstore` | ✅ | Larger | Needs Play Services, more flaky headless |

**Use `google_apis` (no Play Store)** for automated testing.

## File Structure Generated (Example)

```
app/src/main/java/com/thresholdinc/luxe/
├── ui/
│   ├── LuxeThresholdApp.kt          # Navigation graph + screen switcher
│   ├── screens/
│   │   ├── SplashScreen.kt
│   │   ├── OnboardingScreen.kt
│   │   ├── LoginScreen.kt
│   │   ├── SignUpScreen.kt
│   │   ├── ForgotPasswordScreen.kt
│   │   ├── PrivacyPolicyScreen.kt
│   │   ├── TermsOfServiceScreen.kt
│   │   ├── SettingsScreen.kt
│   │   ├── LogoutConfirmationScreen.kt
│   │   ├── InquiriesScreen.kt       # existing
│   │   ├── LuxeScreen.kt            # existing
│   │   └── ScheduleScreen.kt        # existing
│   └── components/
│       └── GlassCard.kt             # existing
├── core/
│   ├── LuxeCore.kt                  # existing (decision logic)
│   └── LuxeSchema.kt                # existing
├── data/
│   └── EncryptedVault.kt            # extended (user auth + config)
├── domain/
│   ├── LuxeAction.kt                # existing
│   └── Inquiry.kt                   # existing
└── MainActivity.kt                  # existing
```

## Ponytail Notes

- One-shot `agy` prompt replaces 10+ manual file edits
- Headless emulator + `adb exec-out screencap` = visual verification without VNC
- SQLCipher first-open lag is the #1 cause of "stuck splash" — always wrap + fallback
- `local.properties` must exist before `./gradlew` — `sdk.dir=/home/ae/android-sdk`
- `agy` output is plain text, not JSON — don't expect envelope

## Checkpointing Showcase Projects ("save where its at")

When user says "save where its at for now. it still needs a lot of work. push it to gh":

1. **Scope doc first** — if product doc doesn't exist, write comprehensive scope (see `references/insidher-product-scope-pattern.md`) before committing. Includes dual-agent rules, platform strategy, theme, paywall, referrals, work packages.
2. **Update README** — point to scope doc.
3. **Add local .gitignore** — Android build artifacts, keystore, simulation, metadata, audit, assets, package.
4. **Root .gitignore** — add `!02_Showcase/**` exception + selective ignores.
5. **Commit + push** — standard message format: `docs(product): full product scope + agent work packages`.

- The showcase dir (e.g. 02_Showcase/THRESHOLD-INC/l…
- Create an inner `.gitignore` in the sub-project with standard Android ignores + WIP exclusions (build/, .gradle/, *.apk, *.keystore, simulation/, audit/, etc.).
- Selectively `git add` source paths only: `app/src/`, `*.gradle`, `settings.gradle`, `gradlew`, `README.md`, inner `.gitignore`.
- Commit with clear WIP language acknowledging "early", "still needs a lot of work", "checkpoint only".
- `git push origin main`.

This pattern keeps build artifacts and secrets out while capturing the current source state for the showcase.

See the updated `references/visible-emulator-linux-testing.md` for the preceding verification step that often triggers the "save" request.

## Product Scope Documentation Pattern

When user asks for "comprehensive markdown doc with clearly defined goals and purpose" for a product:

1. **Structure**: Purpose → Problem → Goals (product + non-goals + metrics) → Identity (brand voice, dual-agent model, philosophy) → Personas → User Journeys → Feature Scope (MVP/v1/later) → Platforms → Visual System → Privacy/Security → Agent behavior → Customizable surfaces → Monetization (paywall + referrals) → Architecture outline → Data model → Work Packages for independent agents → Cross-agent contracts → Dependencies → Acceptance criteria → Risks → Open decisions → Current reality → How to use with agents → Glossary → One-page pitch → Document control

2. **Work packages**: Each WP must have Owner agent type, Inputs, Outputs, Definition of Done. Number them WP-00..WP-NN.

3. **Dual-agent separation**: If product has client-facing + owner-facing agents, make this non-negotiable in §4 with hard rules (separate surfaces forever, labeled drafts, audit path).

4. **Agent-ready**: Write so a smaller independent agent can take ONE WP block and complete it without product invention.

5. **Location**: Save as `docs/PRODUCTNAME_PRODUCT_SCOPE.md` in the project; update `README.md` to point to it.

See `references/insidher-product-scope-pattern.md` for the full template used in this session.

## Agent-Native Client Memory + Decision Core

This workflow pairs directly with ce-agent-native-architecture for Insidher-style apps:

- Vault = agent tools (getOrCreateClient, appendMemory, getClientContext for prompt injection).
- AnitaCore.decideWithContext(inquiry, clientCtx) produces validated action + sovereignty_handoff.
- UI parity: Who Remembers does client CRUD + "Ask Anita"; Anita tab is interactive chat.
- Always: link memory to Client, append on both sides of decide, use getClientContext before call.
- Orchestration: delegate_task for core, terminal edits for wiring, agy for gen, build/install/screenshot.

See `references/insidher-agent-memory-vault.md` for models, vault methods, core, screen updates, and exact build cycle used.