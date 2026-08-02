#!/usr/bin/env bash
# validate-showcase.sh
# Validates all 4 surfaces for a commercial AI showcase project
# Usage: ./validate-showcase.sh /path/to/showcase-root

set -euo pipefail

SHOWCASE_ROOT="${1:-/home/ae/AE/02_Showcase/THRESHOLD-INC}"

echo "========================================"
echo "Commercial Showcase Validation"
echo "Root: $SHOWCASE_ROOT"
echo "========================================"

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

PASS=0
FAIL=0

check() {
    local name="$1"
    local cmd="$2"
    local expected="${3:-}"
    
    echo -n "[$name] "
    if eval "$cmd" >/dev/null 2>&1; then
        echo -e "${GREEN}PASS${NC}"
        ((PASS++))
    else
        echo -e "${RED}FAIL${NC}"
        ((FAIL++))
    fi
}

check_output() {
    local name="$1"
    local cmd="$2"
    local pattern="$3"
    
    echo -n "[$name] "
    if eval "$cmd" 2>&1 | grep -q "$pattern"; then
        echo -e "${GREEN}PASS${NC}"
        ((PASS++))
    else
        echo -e "${RED}FAIL${NC}"
        ((FAIL++))
    fi
}

# ========================================
# SURFACE 1: Kotlin/Gradle
# ========================================
echo ""
echo "=== Surface 1: Kotlin/Gradle Test Runner ==="

ANDROID_APP="$SHOWCASE_ROOT/insidher-v1/android-app"
if [[ -d "$ANDROID_APP" && -f "$ANDROID_APP/gradlew" ]]; then
    check "Gradle wrapper exists" "test -f $ANDROID_APP/gradlew"
    check "Gradle test executes" "cd $ANDROID_APP && ./gradlew test --quiet"
else
    echo -e "[Android App] ${YELLOW}SKIP${NC} (not found at $ANDROID_APP)"
fi

# Core module
CORE="$SHOWCASE_ROOT/insidher-v1/core"
if [[ -d "$CORE" && -f "$CORE/gradlew" ]]; then
    check "Core Gradle test executes" "cd $CORE && ./gradlew test --quiet"
fi

# Contracts module
CONTRACTS="$SHOWCASE_ROOT/insidher-v1/contracts"
if [[ -d "$CONTRACTS" && -f "$CONTRACTS/gradlew" ]]; then
    check "Contracts Gradle test executes" "cd $CONTRACTS && ./gradlew test --quiet"
fi

# ========================================
# SURFACE 2: Cloudflare Workers + Vitest
# ========================================
echo ""
echo "=== Surface 2: Cloudflare Workers + Vitest ==="

WORKERS="$SHOWCASE_ROOT/insidher-v1/workers-backend"
if [[ -d "$WORKERS" && -f "$WORKERS/package.json" ]]; then
    check "package.json exists" "test -f $WORKERS/package.json"
    check "npm install works" "cd $WORKERS && npm install --silent"
    check "Vitest runs" "cd $WORKERS && npx vitest run"
    
    # Check wrangler dev + curl
    echo -n "[Wrangler dev + curl] "
    (cd "$WORKERS" && timeout 15 npx wrangler dev --port 8788 >/tmp/wrangler.log 2>&1 &)
    sleep 5
    if curl -sf http://localhost:8788/ | grep -q "status"; then
        echo -e "${GREEN}PASS${NC}"
        ((PASS++))
    else
        echo -e "${RED}FAIL${NC}"
        ((FAIL++))
    fi
    pkill -f "wrangler dev" 2>/dev/null || true
else
    echo -e "[Workers] ${YELLOW}SKIP${NC} (not found at $WORKERS)"
fi

# ========================================
# SURFACE 3: Android Emulator + ADB SMS
# ========================================
echo ""
echo "=== Surface 3: Android Emulator + ADB SMS ==="

export ANDROID_HOME="${ANDROID_HOME:-~/Android/Sdk}"
export PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$PATH"

check "ANDROID_HOME set" "test -d $ANDROID_HOME"
check "ADB available" "command -v adb"
check "Emulator binary exists" "test -f $ANDROID_HOME/emulator/emulator"

# Check AVDs
if command -v emulator >/dev/null 2>&1; then
    AVD_LIST=$(emulator -list-avds 2>/dev/null || true)
    if echo "$AVD_LIST" | grep -q "luxe-preview"; then
        check "AVD 'luxe-preview' exists" "true"
    else
        echo -e "[AVD luxe-preview] ${YELLOW}MISSING${NC} (found: $AVD_LIST)"
    fi
fi

# Quick emulator boot test (background, with timeout)
echo -n "[Emulator boot test] "
(
    timeout 120s emulator -avd luxe-preview -no-window -no-audio -no-snapshot -no-boot-anim -gpu swiftshader_indirect &
    EMU_PID=$!
    adb wait-for-device
    for i in {1..30}; do
        if [[ $(adb shell getprop sys.boot_completed 2>/dev/null | tr -d '\r') == "1" ]]; then
            break
        fi
        sleep 2
    done
    BOOTED=$(adb shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')
    kill $EMU_PID 2>/dev/null || true
    wait $EMU_PID 2>/dev/null || true
    
    if [[ "$BOOTED" == "1" ]]; then
        echo -e "${GREEN}PASS${NC} (booted)"
        ((PASS++))
    else
        echo -e "${RED}FAIL${NC} (boot_completed=$BOOTED)"
        ((FAIL++))
    fi
)

# SMS test (if emulator booted)
if [[ "$BOOTED" == "1" ]]; then
    echo -n "[SMS send + receive] "
    adb emu sms send 5551234567 "Validation $(date +%s)" 2>/dev/null
    sleep 2
    if adb shell content query --uri content://sms/inbox 2>/dev/null | grep -q "Validation"; then
        echo -e "${GREEN}PASS${NC}"
        ((PASS++))
    else
        echo -e "${RED}FAIL${NC}"
        ((FAIL++))
    fi
fi

# ========================================
# SURFACE 4: Resources
# ========================================
echo ""
echo "=== Surface 4: Resource Availability ==="

check "RAM >= 8GB available" "awk '/MemAvailable/ {print \$2}' /proc/meminfo | xargs -I{} test {} -ge 8000000"
check "CPU cores >= 8" "test $(nproc) -ge 8"
check "Disk free >= 20GB" "df -k /home/ae | awk 'NR==2 {print \$4}' | xargs -I{} test {} -ge 20000000"

# ========================================
# SUMMARY
# ========================================
echo ""
echo "========================================"
echo "VALIDATION SUMMARY"
echo "========================================"
echo -e "Passed: ${GREEN}$PASS${NC}"
echo -e "Failed: ${RED}$FAIL${NC}"

if [[ $FAIL -eq 0 ]]; then
    echo -e "${GREEN}✅ ALL SURFACES READY${NC}"
    exit 0
else
    echo -e "${RED}❌ BLOCKERS PRESENT${NC}"
    exit 1
fi