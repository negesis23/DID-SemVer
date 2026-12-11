---
title: "CLI: Adopt & Swarm"
description: Complete CLI reference for brownfield adoption, subagent dispatch, consensus swarms, hooks, file leases, watchdog, memory, and telemetry.
status: stable
owner: "@didsemver/docs-maintainers"
last_reviewed: 2026-12-10
tags: [reference, cli, swarm, hooks]
hide:
  - footer
---

# CLI Commands: Adopt & Swarm

All commands below accept the global flags `--root <path>` (default `.`) and `--json`.

---

## `didsemver adopt`

Retroactively adopt an existing brownfield codebase into `.agent-gov/` with AST discovery, baseline Merkle reset, legacy debt quarantine, and optional isolated subagents.

```text
usage: didsemver adopt [-h] [--root ROOT] [--json]
                       [--profile {cli,embedded,frontend,fullstack,game,generic,ml-ai,systems,web-api}]
                       [--dry-run] [--agents] [--worktree] [--runner RUNNER]
```

| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--profile` | `choice` | `None` | Override auto-detected governance profile (`cli`, `embedded`, `frontend`, `fullstack`, `game`, `generic`, `ml-ai`, `systems`, `web-api`). |
| `--dry-run` | `flag` | `false` | Preview discovered domains, symbols, and legacy debt as JSON without writing files. |
| `--agents` | `flag` | `false` | Dispatch isolated brownfield adopter subagents with Ed25519 receipts. |
| `--worktree` | `flag` | `false` | Isolate subagent execution in dedicated git worktrees. |
| `--runner` | `str` | `None` | Allowed runner CLI binary (must be in `swarm.allowed_runners`). |

**Exit code**: `0` if `ok`, `1` otherwise.

---

## `didsemver dispatch`

Run isolated ephemeral subagent(s) with Watchdog circuit breaker protection and Ed25519-signed receipts.

```text
usage: didsemver dispatch [-h] [--root ROOT] [--json] [--feature FEATURE]
                          [--all] [--role ROLE] [--runner RUNNER]
```

| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--feature` | `str` | `None` | Specific feature name (omit when using `--all`). |
| `--all` | `flag` | `false` | Dispatch across all active features (also triggered if `--feature` is omitted). |
| `--role` | `str` | `feature-implementer` | Subagent role (`feature-implementer`, `verifier`, `security-auditor`). |
| `--runner` | `str` | `None` | Allowed runner CLI binary (must be in `swarm.allowed_runners`). |

**Exit code**: `0` if all receipts have `status == "COMPLETED"`, `1` otherwise.

---

## `didsemver swarm`

Run the 3-role consensus swarm (`feature-implementer`, `security-auditor`, `verifier`) across active features.

```text
usage: didsemver swarm [-h] [--root ROOT] [--json] [--worktree] [--runner RUNNER]
```

| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--worktree` | `flag` | `false` | Isolate each subagent in a dedicated git worktree. |
| `--runner` | `str` | `None` | Allowed runner CLI binary (must be in `swarm.allowed_runners`). |

**Exit code**: `0` if `blocked_features` is empty, `1` otherwise.

---

## `didsemver hook`

Evaluate an AI CLI or Git hook gatekeeper against a JSON or text payload read from `stdin`.

```text
usage: didsemver hook [-h] [--root ROOT] [--json]
                      [--cli {generic,claude,antigravity,codex,cursor}]
                      hook_name
```

| Argument / Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `hook_name` | `positional` | *required* | Hook event name (e.g., `PreToolUse`, `BeforeTool`, `GitCommitMsg`, `SessionStart`, `PreCompact`, `PreCompress`, `Stop`, `SubagentStop`, `AfterAgent`). |
| `--cli` | `choice` | `generic` | Host CLI response format (`generic`, `claude`, `antigravity`, `codex`, `cursor`). |

**Exit codes**:
- `0`: Hook allowed the operation.
- `2`: **Active Gatekeeper Veto** (anti-tamper, dangerous bash, Conventional Commit failure, governance gate failure, file lease conflict, secret leak, or K2 invariant violation). Host-formatted JSON is printed to `stdout`, and the veto reason is printed to `stderr`.

---

## `didsemver lease`

Manage multi-session file leases in `.agent-gov/FILE_LEASES.json` with automatic stale-lock sweeping.

```text
usage: didsemver lease [-h] [--root ROOT] [--json] [--file FILE]
                       [--session SESSION] [--ttl TTL]
                       {list,acquire,release}
```

| Argument / Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `action` | `positional` | *required* | Lease operation: `list`, `acquire`, or `release`. |
| `--file` | `str` | `None` | Target file path (required for `acquire` and `release`). |
| `--session` | `str` | `cli-session` | Session identifier owning the lease. |
| `--ttl` | `int` | `300` | Lease time-to-live in seconds. |

**Exit code**: `0` on success, `1` if `--file` is missing for `acquire`/`release` or if lease acquisition/release fails.

---

## `didsemver watchdog`

Inspect or reset the Swarm Watchdog circuit breaker (`.agent-gov/WATCHDOG_STATE.json`).

```text
usage: didsemver watchdog [-h] [--root ROOT] [--json] [--feature FEATURE]
                          {status,reset}
```

| Argument / Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `action` | `positional` | *required* | Watchdog operation: `status` or `reset`. |
| `--feature` | `str` | `None` | Filter `reset` to a specific feature (resets all circuits if omitted). |

---

## `didsemver memory`

List secret-scrubbed subagent memory entries.

```text
usage: didsemver memory [-h] [--root ROOT] [--json] [--limit LIMIT]
```

| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--limit` | `int` | `15` | Maximum number of memory entries to return. |

---

## `didsemver telemetry`

Read recent events from `.agent-gov/TELEMETRY_LEDGER.jsonl`.

```text
usage: didsemver telemetry [-h] [--root ROOT] [--json] [--limit LIMIT]
```

| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--limit` | `int` | `20` | Maximum number of recent telemetry events to return. |
