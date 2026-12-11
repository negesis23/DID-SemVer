from __future__ import annotations

import argparse


def register_commands(sub: argparse._SubParsersAction, common: argparse.ArgumentParser) -> None:
    s_plg = sub.add_parser(
        "plugin", help="Install official MCP, hooks, skills, and subagents for AI agent CLIs",
        parents=[common],
    )
    s_plg.add_argument(
        "target",
        choices=["antigravity", "claude", "codex", "cursor", "kilo", "zed", "hermes", "plugin", "all"],
        help="Target AI CLI/editor",
    )

    sub.add_parser("mcp", help="Run DID-SemVer MCP JSON-RPC 2.0 stdio server", parents=[common])

    s_tui = sub.add_parser("tui", help="Launch 24-bit TrueColor Canvas TUI dashboard", parents=[common])
    s_tui.add_argument(
        "--tab", default="dag", choices=["dag", "loop", "semver", "blast", "agents"], help="Initial tab",
    )
