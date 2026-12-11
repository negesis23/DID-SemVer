from __future__ import annotations

_GOV_CMDS = frozenset({
    "init", "validate", "status", "compile", "promote", "demote",
    "diff", "blast-radius", "doctor", "export", "learn", "index",
    "verify", "keys", "resolve", "changelog", "docs",
})

_LIFE_CMDS = frozenset({
    "add-feature", "list-features", "deprecate-feature", "remove-feature",
    "add-rule", "add-adr", "add-prd", "add-rfc", "add-sop",
})

_ADOPT_SWARM_CMDS = frozenset({
    "adopt", "dispatch", "swarm", "hook", "lease", "watchdog", "memory", "telemetry",
})

_SYS_CMDS = frozenset({"plugin", "tui", "mcp"})
