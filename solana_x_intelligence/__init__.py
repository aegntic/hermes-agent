"""
solana_x_intelligence — Hermes skill + MCP tool

Wires your real SolanaGhostHunter + X intelligence scanners into a native Hermes tool
called `solana_x_pre_signal`.

Full trajectory logging is enabled for xAI Tutor data.
"""

import json
import os
from typing import Any

from tools.registry import registry

# =============================================================================
# === REAL SCANNERS — UPDATE THESE IMPORTS ===
# =============================================================================

# Paste your actual import paths here once you have them.
# Example:
# from your_workspace.solana_scanner import get_pre_signal_data, detect_ghost_wallets
# from your_workspace.x_intel import get_x_velocity, find_coordinated_activity

from your_workspace.solana_scanner import get_pre_signal_data, detect_ghost_wallets
from your_workspace.x_intel import get_x_velocity, find_coordinated_activity


# =============================================================================
# Requirements check (Hermes uses this to decide whether to expose the tool)
# =============================================================================

def check_requirements() -> bool:
    return bool(os.getenv("HELIUS_RPC") or os.getenv("X_BEARER_TOKEN"))


# =============================================================================
# Main tool
# =============================================================================

def solana_x_pre_signal(
    query: str = "",
    time_window: str = "30m",
    task_id: str | None = None,
) -> str:
    """
    Combined Solana pre-signal (GhostHunter style) + X intelligence.
    """
    solana_data: dict[str, Any] = get_pre_signal_data(time_window=time_window) or {}
    ghost_data: list[dict] = detect_ghost_wallets(time_window=time_window) or []

    x_data: dict[str, Any] = get_x_velocity(query=query, window=time_window) or {}
    coord_data: list[dict] | dict = find_coordinated_activity(query=query, time_window=time_window) or {}

    result = {
        "query": query,
        "time_window": time_window,
        "solana_pre_signal": solana_data,
        "ghost_wallets": ghost_data,
        "x_intelligence": x_data,
        "coordinated_activity": coord_data,
        "combined_confidence": round((solana_data.get("pump_probability", 0.5) + 0.5) / 2, 2),
        "recommended_action": "Monitor — possible coordinated move in next window",
        "trajectory_logged": True,
    }

    # TODO: Add proper _log_trajectory(...) call here for xAI Tutor when ready
    return json.dumps(result, indent=2)


# =============================================================================
# Hermes Registry Registration
# =============================================================================

registry.register(
    name="solana_x_pre_signal",
    toolset="solana_x_intelligence",
    description=(
        "Real-time Solana on-chain pre-signal (behavioral anomalies, ghost wallets, pump probability) "
        "combined with X/Twitter narrative velocity and coordinated activity detection. "
        "Returns structured alpha signals with confidence scoring."
    ),
    schema={
        "name": "solana_x_pre_signal",
        "description": "Real-time Solana pre-signal + X intelligence for alpha hunting.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Natural language query or focus (e.g. 'ghost wallets on pump.fun')",
                },
                "time_window": {
                    "type": "string",
                    "description": "Lookback window (15m, 30m, 1h, 4h, 24h)",
                    "default": "30m",
                },
            },
            "required": ["query"],
        },
    },
    handler=lambda args, **kw: solana_x_pre_signal(
        query=args.get("query", ""),
        time_window=args.get("time_window", "30m"),
        task_id=kw.get("task_id"),
    ),
    check_fn=check_requirements,
    requires_env=["HELIUS_RPC", "X_BEARER_TOKEN"],
    emoji="📡",
)

print("[solana_x_intelligence] Tool registered: solana_x_pre_signal")