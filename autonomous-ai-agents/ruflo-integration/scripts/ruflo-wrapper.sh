#!/bin/bash
# Ruflo wrapper for Hermes quick_commands - handles argument passing

set -euo pipefail

CMD="${1:-}"
shift || true

case "$CMD" in
    "memory-search")
        exec ruflo memory search -q "$*"
        ;;
    "agent-spawn")
        # Support: /ruflo:agent-spawn -t coder --name my-agent
        exec ruflo agent spawn "$@"
        ;;
    "swarm-init")
        exec ruflo swarm init "$@"
        ;;
    "config-get")
        exec ruflo config get "$@"
        ;;
    "config-set")
        exec ruflo config set "$@"
        ;;
    *)
        # Pass through any other ruflo command
        exec ruflo "$CMD" "$@"
        ;;
esac