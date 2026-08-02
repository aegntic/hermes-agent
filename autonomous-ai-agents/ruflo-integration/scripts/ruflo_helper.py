#!/usr/bin/env python3
"""
Ruflo CLI helper for Hermes skills.
Run ruflo commands programmatically with structured output.
"""

import subprocess
import json
import sys
from typing import List, Dict, Any, Optional


def run_ruflo(command: List[str], format_json: bool = False, cwd: Optional[str] = None) -> Dict[str, Any]:
    """
    Run a ruflo command and return structured result.
    
    Args:
        command: List of command parts (e.g., ["agent", "list"])
        format_json: If True, add --format json flag
        cwd: Working directory (optional)
    
    Returns:
        Dict with: exit_code, stdout, stderr, parsed_json (if format_json and valid)
    """
    cmd = ["ruflo"] + command
    if format_json:
        cmd.append("--format")
        cmd.append("json")
    
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        cwd=cwd
    )
    
    output = {
        "exit_code": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "success": result.returncode == 0
    }
    
    if format_json and result.stdout.strip():
        try:
            output["parsed_json"] = json.loads(result.stdout)
        except json.JSONDecodeError:
            output["parsed_json"] = None
    
    return output


# Convenience functions for common operations
def ruflo_status(format_json: bool = False) -> Dict[str, Any]:
    return run_ruflo(["status"], format_json=format_json)


def ruflo_agent_list(format_json: bool = False) -> Dict[str, Any]:
    return run_ruflo(["agent", "list"], format_json=format_json)


def ruflo_agent_spawn(agent_type: str, name: Optional[str] = None, interactive: bool = False, format_json: bool = False) -> Dict[str, Any]:
    cmd = ["agent", "spawn", "-t", agent_type]
    if name:
        cmd.extend(["-n", name])
    if interactive:
        cmd.append("-i")
    return run_ruflo(cmd, format_json=format_json)


def ruflo_swarm_init(v3_mode: bool = True, agents: int = 5, format_json: bool = False) -> Dict[str, Any]:
    cmd = ["swarm", "init"]
    if v3_mode:
        cmd.append("--v3-mode")
    cmd.extend(["-n", str(agents)])
    return run_ruflo(cmd, format_json=format_json)


def ruflo_swarm_status(format_json: bool = False) -> Dict[str, Any]:
    return run_ruflo(["swarm", "status"], format_json=format_json)


def ruflo_memory_search(query: str, limit: int = 10, format_json: bool = False) -> Dict[str, Any]:
    return run_ruflo(["memory", "search", "-q", query, "-l", str(limit)], format_json=format_json)


def ruflo_memory_store(key: str, value: str, format_json: bool = False) -> Dict[str, Any]:
    return run_ruflo(["memory", "store", "-k", key, "-v", value], format_json=format_json)


def ruflo_memory_recall(key: str, format_json: bool = False) -> Dict[str, Any]:
    return run_ruflo(["memory", "recall", "-k", key], format_json=format_json)


def ruflo_mcp_start(format_json: bool = False) -> Dict[str, Any]:
    return run_ruflo(["mcp", "start"], format_json=format_json)


def ruflo_mcp_stop(format_json: bool = False) -> Dict[str, Any]:
    return run_ruflo(["mcp", "stop"], format_json=format_json)


def ruflo_mcp_status(format_json: bool = False) -> Dict[str, Any]:
    return run_ruflo(["mcp", "status"], format_json=format_json)


def ruflo_autopilot_start(format_json: bool = False) -> Dict[str, Any]:
    return run_ruflo(["autopilot", "start"], format_json=format_json)


def ruflo_autopilot_stop(format_json: bool = False) -> Dict[str, Any]:
    return run_ruflo(["autopilot", "stop"], format_json=format_json)


def ruflo_autopilot_status(format_json: bool = False) -> Dict[str, Any]:
    return run_ruflo(["autopilot", "status"], format_json=format_json)


def ruflo_doctor(format_json: bool = False) -> Dict[str, Any]:
    return run_ruflo(["doctor"], format_json=format_json)


def ruflo_daemon_start(format_json: bool = False) -> Dict[str, Any]:
    return run_ruflo(["daemon", "start"], format_json=format_json)


def ruflo_config_list(format_json: bool = False) -> Dict[str, Any]:
    return run_ruflo(["config", "list"], format_json=format_json)


if __name__ == "__main__":
    # CLI usage: python ruflo_helper.py <command> [args...]
    if len(sys.argv) < 2:
        print("Usage: ruflo_helper.py <command> [args...]")
        print("Commands: status, agent-list, agent-spawn, swarm-init, swarm-status,")
        print("          memory-search, memory-store, memory-recall, mcp-start, mcp-stop,")
        print("          mcp-status, autopilot-start, autopilot-stop, autopilot-status,")
        print("          doctor, daemon-start, config-list")
        sys.exit(1)
    
    cmd = sys.argv[1]
    args = sys.argv[2:]
    
    result = None
    if cmd == "status":
        result = ruflo_status(format_json=True)
    elif cmd == "agent-list":
        result = ruflo_agent_list(format_json=True)
    elif cmd == "agent-spawn":
        if len(args) < 1:
            print("Usage: agent-spawn <type> [name]")
            sys.exit(1)
        result = ruflo_agent_spawn(args[0], args[1] if len(args) > 1 else None, format_json=True)
    elif cmd == "swarm-init":
        result = ruflo_swarm_init(format_json=True)
    elif cmd == "swarm-status":
        result = ruflo_swarm_status(format_json=True)
    elif cmd == "memory-search":
        if len(args) < 1:
            print("Usage: memory-search <query>")
            sys.exit(1)
        result = ruflo_memory_search(args[0], format_json=True)
    elif cmd == "memory-store":
        if len(args) < 2:
            print("Usage: memory-store <key> <value>")
            sys.exit(1)
        result = ruflo_memory_store(args[0], args[1], format_json=True)
    elif cmd == "memory-recall":
        if len(args) < 1:
            print("Usage: memory-recall <key>")
            sys.exit(1)
        result = ruflo_memory_recall(args[0], format_json=True)
    elif cmd == "mcp-start":
        result = ruflo_mcp_start(format_json=True)
    elif cmd == "mcp-stop":
        result = ruflo_mcp_stop(format_json=True)
    elif cmd == "mcp-status":
        result = ruflo_mcp_status(format_json=True)
    elif cmd == "autopilot-start":
        result = ruflo_autopilot_start(format_json=True)
    elif cmd == "autopilot-stop":
        result = ruflo_autopilot_stop(format_json=True)
    elif cmd == "autopilot-status":
        result = ruflo_autopilot_status(format_json=True)
    elif cmd == "doctor":
        result = ruflo_doctor(format_json=True)
    elif cmd == "daemon-start":
        result = ruflo_daemon_start(format_json=True)
    elif cmd == "config-list":
        result = ruflo_config_list(format_json=True)
    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)
    
    print(json.dumps(result, indent=2))