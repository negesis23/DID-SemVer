from __future__ import annotations

SAFE_GITIGNORE_ENTRIES = [
    ".env", ".env.*", "*.pem", "*.key",
    ".agent-gov/MEMORY_VAULT/", ".agent-gov/TELEMETRY_LEDGER.jsonl",
    ".agent-gov/SWARM_LOG.jsonl", ".agent-gov/.worktrees/",
    ".agent-gov/.keys/", ".agent-gov/VIOLATIONS.md",
    ".agent-gov/FILE_LEASES.json", ".agent-gov/WATCHDOG_STATE.json",
    ".agent-gov/LEAN_INDEX.md",
]

PROTECTED_BRANCHES = frozenset({"main", "master"})
