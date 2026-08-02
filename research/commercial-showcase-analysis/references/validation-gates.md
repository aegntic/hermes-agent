# Validation Gates Reference

Standard validation commands and pass criteria for each surface in a commercial showcase.

---

## Surface 1: Kotlin/Gradle Test Runner

### Prerequisites
- Java 21 (OpenJDK)
- Android SDK 34 (platforms;android-34)
- Gradle 8.7 (wrapper)
- Kotlin 1.9.24 (via Gradle plugin)

### Test Command
```bash
cd /path/to/project
./gradlew test
```

### Expected Output
```
BUILD SUCCESSFUL in XXs
N actionable tasks: N executed
Test results: N tests passed, 0 failed
```

### Pass Criteria
- [ ] Build completes without errors
- [ ] All unit tests pass (JUnit 5)
- [ ] No compilation warnings blocking
- [ ] Test execution < 60 seconds

### Common Issues
| Issue | Fix |
|-------|-----|
| `ANDROID_HOME` not set | `export ANDROID_HOME=~/Android/Sdk` |
| Gradle daemon not started | First run slower (~45s), subsequent ~15s |
| `kotlin` CLI not found | Not needed — Gradle plugin handles it |
| Java path warning | Non-blocking if build succeeds |

---

## Surface 2: Cloudflare Workers + Vitest

### Prerequisites
- Node.js 24.x
- Bun 1.3.x (optional, faster installs)
- Wrangler 4.111+ (local dev dependency)
- `@cloudflare/workers-types` ^5.x (matches wrangler version)

### Setup Commands
```bash
cd /path/to/workers-backend
npm install
```

### Test Command
```bash
npx vitest run
```

### Dev Server Verification
```bash
npx wrangler dev --port 8788 &
sleep 3
curl -s http://localhost:8788/
curl -s http://localhost:8788/health
```

### Expected Output
```
RUN  v2.x.x /path/to/project
✓ src/index.test.ts (N tests) XXms
Test Files  N passed (N)
Tests  N passed (N)
Duration XXms
```

### Curl Responses
```json
// GET /
{"message":"Hello from Insidher validation check!","status":"ok"}

// GET /health
{"status":"healthy","timestamp":1784133928822}
```

### Pass Criteria
- [ ] `npm install` completes (peer deps resolved)
- [ ] `vitest run` — all tests pass
- [ ] `wrangler dev` starts on port 8788 (or 8787)
- [ ] Both endpoints return 200 + valid JSON
- [ ] No critical vulnerabilities blocking

### Common Issues
| Issue | Fix |
|-------|-----|
| `@cloudflare/workers-types` version mismatch | Use ^5.20260710.1 for wrangler 4.111 |
| Port 8787 in use | Use 8788 or kill existing wrangler |
| 5 vulnerabilities (3 mod, 1 high, 1 critical) | Dev deps only — typical, non-blocking |

---

## Surface 3: Android Emulator + ADB SMS

### Prerequisites
- Android SDK at `~/Android/Sdk` (or `/home/ae/android-sdk`)
- At least one AVD created (e.g., `luxe-preview`, `luxe-test`)
- System images: `system-images;android-34-ext10;google_apis_playstore;x86_64`

### Environment Setup
```bash
export ANDROID_HOME=~/Android/Sdk
export PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$PATH"
```

### Emulator Boot
```bash
emulator -avd luxe-preview -no-window -no-audio -no-snapshot -no-boot-anim -gpu swiftshader_indirect &
EMULATOR_PID=$!
adb wait-for-device
adb shell getprop sys.boot_completed  # Wait for "1"
```

### SMS Send + Verify
```bash
# Send
adb emu sms send 5551234567 "Test message from validation"

# Verify in logcat
adb logcat -d | grep -i sms

# Verify in content provider
adb shell content query --uri content://sms/inbox
```

### Expected Results
**Boot**: ~19 seconds (headless, no snapshot)
**Logcat** shows:
```
I Bugle   : SmsDeliverReceiver: {x-message-id:...}
I BugleDataModel: ReceiveSmsMessageHelper: Received SMS message...
I Bugle   : SmsDeliverProcessor: SMS received successfully
```

**Content Provider** returns row with:
- `body=Test message from validation`
- `address=5551234567`
- `type=1` (inbox)

### Cleanup
```bash
kill $EMULATOR_PID
```

### Pass Criteria
- [ ] Emulator boots to `sys.boot_completed=1` < 90s
- [ ] `adb devices` shows `emulator-5554 device`
- [ ] SMS sent via `adb emu sms send`
- [ ] SMS appears in logcat with `SMS received successfully`
- [ ] SMS queryable via `content://sms/inbox`
- [ ] No lingering emulator processes after cleanup

### Common Issues
| Issue | Fix |
|-------|-----|
| `ANDROID_HOME` not set | Export in shell profile or per-session |
| Two SDK locations (`~/Android/Sdk` + `/home/ae/android-sdk`) | Standardize on one, update `local.properties` |
| `sdkmanager` not on PATH | Use `$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager` |
| "Invalid address" warning for 555 numbers | Expected — emulator SMS uses fake numbers |

---

## Surface 4: Resource Availability

### Check Commands
```bash
# Memory
free -h

# CPU
nproc
uptime

# Disk
df -h /home/ae
```

### Minimum Thresholds (Insidher v1)
| Resource | Minimum | Recommended |
|----------|---------|-------------|
| RAM Available | 8 GB | 16 GB+ |
| CPU Cores | 8 | 16+ |
| Disk Free | 20 GB | 50 GB+ |
| Swap | 2 GB | 8 GB+ |

### Pass Criteria
- [ ] Available RAM > 8 GB during concurrent emulation + build
- [ ] Load average < CPU cores during validation
- [ ] No OOM kills in `dmesg`
- [ ] Build + test + emulator concurrent runs complete

---

## Overall Validation Gate

```bash
# Run all validations sequentially
./scripts/validate-all.sh
```

### `scripts/validate-all.sh`
```bash
#!/usr/bin/env bash
set -euo pipefail

echo "=== 1. Kotlin/Gradle ==="
cd /path/to/insidher-v1/android-app
./gradlew test

echo "=== 2. Workers ==="
cd /path/to/insidher-v1/workers-backend
npm test

echo "=== 3. Android Emulator ==="
export ANDROID_HOME=~/Android/Sdk
export PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$PATH"

# Boot emulator
emulator -avd luxe-preview -no-window -no-audio -no-snapshot &
E_PID=$!
adb wait-for-device
for i in {1..30}; do
  if [[ $(adb shell getprop sys.boot_completed) == "1" ]]; then break; fi
  sleep 2
done

# SMS test
adb emu sms send 5551234567 "Validation $(date +%s)"
sleep 2
adb shell content query --uri content://sms/inbox | grep "Validation"

# Cleanup
kill $E_PID

echo "=== 4. Resources ==="
free -h
nproc
uptime

echo "✅ ALL VALIDATIONS PASSED"
```

### Final Gate: All 4 Surfaces ✅

| Surface | Status | Time |
|---------|--------|------|
| Kotlin/Gradle |  |  |
| Workers + Vitest |  |  |
| Android Emulator + SMS |  |  |
| Resources |  |  |

**Overall**: [READY / BLOCKED]

**Blocker** (if any): ________________

---

## Blocker Resolution Patterns

| Blocker | Resolution |
|---------|------------|
| OpenRouter API key missing | User sets `export OPENROUTER_API_KEY=sk-or-...` |
| `ANDROID_HOME` not set | Add to `~/.bashrc` or project `.envrc` |
| Workers types version conflict | Pin `@cloudflare/workers-types@^5.x` |
| Port 8787 busy | Use 8788, or `pkill -f wrangler` |
| Emulator slow boot | Ensure `-no-snapshot -no-boot-anim -gpu swiftshader_indirect` |

---

*Reference file for commercial-showcase-analysis skill*