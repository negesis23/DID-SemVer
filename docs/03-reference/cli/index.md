---
title: CLI Reference
description: Complete command-line reference for didsemver v0.1.0, covering global flags, command groups, aliases, and exit behavior.
status: stable
owner: "@didsemver/docs-maintainers"
last_reviewed: 2026-12-10
tags: [reference, cli]
hide:
  - footer
---

# CLI Reference

The `didsemver` CLI (v0.1.0) is the Evidence-Based Governance Compiler, Lifecycle Manager, and Sovereign Git control plane.

## Global Options

All subcommands inherit the common parent flags (`_common_parent`), and the root parser exposes `--version`:

| Flag | Scope | Default | Description |
| :--- | :--- | :--- | :--- |
| `-V`, `--version` | Root only | — | Print `didsemver 0.1.0` and exit `0` (fast-path `<20ms` startup). |
| `-h`, `--help` | Root & all subcommands | — | Show help message and exit `0`. |
| `--root <path>` | All subcommands | `.` | Project root directory containing (or to initialize) `.agent-gov/`. |
| `--json` | All subcommands | `false` | Emit machine-readable JSON output to `stdout` instead of Rich panels or text summaries. |

## Command Groups

| Group | Commands | Reference |
| :--- | :--- | :--- |
| **Governance** | `init`, `validate`, `status`, `compile`, `promote`, `demote`, `diff`, `blast-radius`, `doctor`, `export`, `verify`, `resolve`, `learn`, `index`, `keys`, `changelog`, `docs` | [Governance Commands](governance.md) |
| **Lifecycle** | `add-feature`, `list-features`, `deprecate-feature`, `remove-feature`, `add-rule`, `add-adr`, `add-prd`, `add-rfc`, `add-sop` | [Lifecycle Commands](lifecycle.md) |
| **Adopt & Swarm** | `adopt`, `dispatch`, `swarm`, `hook`, `lease`, `watchdog`, `memory`, `telemetry` | [Adopt & Swarm Commands](adopt-swarm.md) |
| **Git & System** | `git`, `plugin`, `mcp`, `tui` | [Git & System Commands](git-and-system.md) |

## Quick Usage Patterns

```bash
# Initialize a web-api governed repository
didsemver init --profile web-api

# Read-only gate check (exit 1 on BLOCKER)
didsemver validate --stage 0x02-ALP --strict --json

# Compile, sign MANIFEST.lock, and bump Dual-Layer DID-SemVer
didsemver compile --stage 0x02-ALP --strict

# Start the 30-tool MCP stdio server
didsemver mcp --root /path/to/repo
```

See [Exit Codes & Gatekeeper Catalog](../exit-codes.md) for POSIX exit codes (`0`, `1`, `2`, `130`) and violation codes.
