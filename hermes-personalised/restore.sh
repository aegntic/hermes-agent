#!/bin/bash
set -euo pipefail

# Hermes Personal Restore
# Uses age (https://github.com/FiloSottile/age) for modern passphrase encryption

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENCRYPTED_FILE="$SCRIPT_DIR/secrets.tar.gz.age"

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; NC='\033[0m'
error() { echo -e "${RED}✗ $*${NC}" >&2; }
success() { echo -e "${GREEN}✓ $*${NC}"; }
info() { echo -e "${YELLOW}→ $*${NC}"; }

if ! command -v age >/dev/null 2>&1; then
    error "age not found. Install with:"
    echo "  curl -LO https://github.com/FiloSottile/age/releases/latest/download/age-v1.3.1-linux-amd64.tar.gz"
    echo "  tar xzf age-*.tar.gz && sudo mv age/age* /usr/local/bin/"
    exit 1
fi

if [ ! -f "$ENCRYPTED_FILE" ]; then
    error "Encrypted file not found: $ENCRYPTED_FILE"
    exit 1
fi

echo "Hermes Personal Restore"
echo "======================="
printf "Enter PIN: "
read -s PIN
echo

TEMP_TAR="/tmp/hermes-secrets-$$.tar.gz"
trap 'rm -f "$TEMP_TAR"' EXIT

if age -d -p -o "$TEMP_TAR" "$ENCRYPTED_FILE" <<< "$PIN" 2>/dev/null; then
    mkdir -p ~/.hermes
    tar -xzf "$TEMP_TAR" -C ~/.hermes
    success "Secrets restored"
    info ".env and auth.json written to ~/.hermes/"
else
    error "Decryption failed (wrong PIN or file corrupted)"
    exit 1
fi

success "Restore complete. Run 'hermes doctor' to verify."
