from __future__ import annotations

import argparse


def register_commands(sub: argparse._SubParsersAction, common: argparse.ArgumentParser) -> None:
    def _add(name: str, help_text: str) -> argparse.ArgumentParser:
        return sub.add_parser(name, help=help_text, description=help_text, parents=[common])

    from didsemver.adapters.config import supported_profiles

    s_adp = _add("adopt", "Retroactively adopt an existing brownfield codebase into .agent-gov/")
    s_adp.add_argument(
        "--profile", default=None, choices=supported_profiles(),
        help="Override auto-detected governance profile",
    )
    s_adp.add_argument(
        "--dry-run", action="store_true",
        help="Preview discovered domains, symbols, and legacy debt without writing files",
    )
    s_adp.add_argument(
        "--agents", action="store_true",
        help="Dispatch isolated brownfield adopter subagents with Ed25519 receipts",
    )
    s_adp.add_argument(
        "--worktree", action="store_true", help="Isolate subagent execution in dedicated git worktrees",
    )
    s_adp.add_argument("--runner", default=None, help="Allowed runner CLI binary")

    s_dsp = _add("dispatch", "Run isolated subagent(s) with watchdog circuit breaker and Ed25519 receipts")
    s_dsp.add_argument("--feature", default=None, help="Specific feature name (omit with --all)")
    s_dsp.add_argument("--all", action="store_true", help="Dispatch across all features")
    s_dsp.add_argument("--role", default="feature-implementer", help="Subagent role")
    s_dsp.add_argument("--runner", default=None, help="Allowed runner CLI binary")

    s_sw = _add("swarm", "Run 3-role consensus swarm (implementer, security-auditor, verifier)")
    s_sw.add_argument(
        "--worktree", action="store_true", help="Isolate each subagent in a dedicated git worktree",
    )
    s_sw.add_argument("--runner", default=None, help="Allowed runner CLI binary")

    s_hk = _add("hook", "Evaluate AI CLI or Git hook gatekeeper from stdin")
    s_hk.add_argument("hook_name", help="Hook name (e.g. PreToolUse, GitCommitMsg, PreCompact, Stop)")
    s_hk.add_argument(
        "--cli", default="generic", choices=["generic", "claude", "antigravity", "codex", "cursor"],
        help="Host CLI response format",
    )

    s_ls = _add("lease", "Manage multi-session file leases with stale-lock auto-sweep")
    s_ls.add_argument("action", choices=["list", "acquire", "release"], help="Lease operation")
    s_ls.add_argument("--file", default=None, help="Target file path (required for acquire/release)")
    s_ls.add_argument("--session", default="cli-session", help="Session identifier")
    s_ls.add_argument("--ttl", type=int, default=300, help="Lease TTL in seconds")

    s_wd = _add("watchdog", "Inspect or reset Swarm Watchdog circuit breaker")
    s_wd.add_argument("action", choices=["status", "reset"], help="Watchdog action")
    s_wd.add_argument("--feature", default=None, help="Filter reset by feature")

    s_mem = _add("memory", "List secret-scrubbed subagent memory entries")
    s_mem.add_argument("--limit", type=int, default=15, help="Max entries to show")

    s_tel = _add("telemetry", "Read recent TELEMETRY_LEDGER.jsonl events")
    s_tel.add_argument("--limit", type=int, default=20, help="Max events to show")
