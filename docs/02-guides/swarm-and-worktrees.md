---
title: Swarm, Leases & Watchdog
description: Coordinate parallel multi-agent execution using 3-role consensus swarms, isolated Git worktrees, TTY guards, TTL file leases, watchdog circuit breakers, and failure-to-invariant learning.
status: stable
owner: "@didsemver/core-engineers"
last_reviewed: 2026-12-11
tags: [guides, swarm, worktrees, leases, watchdog, learner]
hide:
  - footer
---

# Swarm, Leases & Watchdog

When multiple AI coding agents work concurrently on a repository, uncoordinated edits cause race conditions, merge conflicts, infinite retry loops, and unverifiable "self-certified" completions. DID-SemVer solves this with five coordinated runtime primitives: **3-role consensus swarms**, **Git worktree isolation**, **non-TTY guards**, **TTL file leases**, and a **watchdog circuit breaker** paired with a **failure-to-invariant learner**.

---

## 1. The 3-Role Consensus Swarm (`didsemver swarm`)

Stage `0x04-RCD` (Release Candidate) requires **3/3 Ed25519-signed `COMPLETED` receipts** for every active `FEAT_*` module—one from each independent role:

1. **`feature-implementer`**: Scoped to a single `FEAT_*` module; implements code and tests bound to `SPECS.md`.
2. **`security-auditor`**: Read-only auditor verifying K2 invariants, secret hygiene, and AST safety.
3. **`verifier`**: Executes `verify.cmd`, checks AST symbols, and confirms real test assertions.

Run the full consensus swarm across all active features:

```bash
didsemver swarm --worktree
```

Or dispatch a targeted subagent for a single feature or role:

```bash
didsemver dispatch --feature BILLING --role verifier --runner claude
didsemver dispatch --all --role security-auditor
```

Signed receipts are written to `.agent-gov/SUBAGENT_RECEIPTS/SUB-<FEATURE>-<ROLE>.json` and verified by `didsemver verify` and the `0x04-RCD` gatekeeper.

---

## 2. Git Worktree Isolation & Non-TTY Guard

### Worktree Isolation (`--worktree`)

Passing `--worktree` to `didsemver swarm --worktree` or `didsemver adopt --agents --worktree` spawns each subagent in an isolated temporary Git worktree rather than mutating your primary working directory. This prevents concurrent workers from clobbering uncommitted files or interfering with each other's test runs.

### Non-TTY Guard (`non_tty_env` / `tty_guard`)

Autonomous subagents invoked from a parent CLI or CI runner can hang indefinitely if they prompt for interactive terminal input or emit raw ANSI escape codes. DID-SemVer's orchestrator automatically:

- Enforces non-interactive environment variables (`CI=true`, `TERM=dumb`, `NO_COLOR=1`, etc.) via `non_tty_env`.
- Guards against missing TTYs (`tty_guard`) and strips ANSI control sequences from captured subagent logs.
- Enforces `swarm.allowed_runners` (`["claude", "agy", "codex", "cursor-agent"]` by default) and `swarm.timeout_s` (`180` seconds by default) from `.agent-gov/config.yaml`.

### Relevant `swarm` Configuration Keys

```yaml
swarm:
  timeout_s: 180
  lease_ttl_s: 300
  watchdog_max_failures: 3
  summary_max_chars: 400
  log_preview_chars: 120
  console_max_chars: 220
  capsule_max_prompt_chars: 6000
  max_workers: 4
  allowed_runners:
    - claude
    - agy
    - codex
    - cursor-agent
```

---

## 3. Multi-Session File Leases (`didsemver lease`)

To prevent two concurrent agent sessions from editing the same file simultaneously, DID-SemVer maintains TTL-based locks in `.agent-gov/FILE_LEASES.json`:

```bash
# Acquire a 300-second lease for session agent-1
didsemver lease acquire --file src/billing/service.py --session agent-1 --ttl 300

# Inspect active leases (automatically sweeps expired TTLs and dead PIDs)
didsemver lease list

# Release the lease when done
didsemver lease release --file src/billing/service.py --session agent-1
```

When AI CLI hooks are installed (`didsemver plugin all`), `PreToolUse` / `BeforeTool` / `preToolUse` automatically check `FILE_LEASES.json` and exit with code `2` if a different session holds an active lease on the target file.

---

## 4. Watchdog Circuit Breaker (`didsemver watchdog`)

If a subagent repeatedly fails on the same feature (exceeding `swarm.watchdog_max_failures`, default `3`), the Watchdog trips the circuit breaker in `.agent-gov/WATCHDOG_STATE.json` to halt wasteful token burn and surface the failure to a human operator.

```bash
# Inspect circuit-breaker state across all features
didsemver watchdog status

# Reset the circuit breaker after fixing the root cause
didsemver watchdog reset --feature FEAT_BILLING
```

*(See also [SOP-001: Circuit Breaker Recovery](../05-governance/runbooks/SOP-001-circuit-breaker-recovery.md).)*

---

## 5. Failure-to-Invariant Learner (`didsemver learn`)

Whenever a subagent or developer makes a recurring mistake—such as using raw SQL string interpolation, calling a deprecated helper, or leaving a dangerous pattern behind—promote that lesson into a permanent **K2 Architectural Invariant** so the `0x02-ALP` gatekeeper blocks it automatically in the future:

```bash
didsemver learn \
  --id LRN-10 \
  --title "No Raw SQL" \
  --pattern "SELECT \*" \
  --message "Use parameterized queries instead of raw SELECT * strings" \
  --kind pattern
```

- `--kind pattern`: Matches a regular expression against source code.
- `--kind call`: Matches a function/method call (`<name>(...)`) in source code.

Via MCP, agents can also call `didsemver_learn_invariant` and `didsemver_capture_memory` to record secret-scrubbed lessons and refresh `.agent-gov/LEAN_INDEX.md`.

---

## Related Guides

- [MCP & Multi-CLI Plugins](mcp-and-plugins.md)
- [CI/CD Quality Gates](ci-cd-gates.md)
- [Custom Security & Analysis Rules](custom-security-and-analysis-rules.md)
