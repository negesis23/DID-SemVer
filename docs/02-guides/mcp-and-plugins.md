---
title: MCP & Multi-CLI Plugins
description: Configure all 30 JSON-RPC 2.0 MCP tools (including didsemver_narrate), install hooks, skills, and 9 specialist subagents across Claude Code, Gemini CLI, Antigravity, Codex, Cursor, Zed, Kilo, and Hermes.
status: stable
owner: "@didsemver/maintainers"
last_reviewed: 2026-12-11
tags: [guides, mcp, plugins, hooks, subagents]
hide:
  - footer
---

# MCP & Multi-CLI Plugins (30 Tools)

DID-SemVer (`v0.1.0`) provides native **Model Context Protocol (MCP)** integration over stdio (`didsemver mcp`) and a one-command plugin ecosystem installer (`didsemver plugin <target>`) that wires MCP servers, fail-closed hook gatekeepers, orchestrator skills, and **9 specialist subagents** across major AI coding CLIs and editors.

---

## Installing Plugins Across AI Coding CLIs

Run `didsemver plugin <target>` from your project root:

```bash
# Install integrations for all supported AI CLIs and editors
didsemver plugin all

# Or target a specific tool:
didsemver plugin claude
didsemver plugin antigravity
didsemver plugin codex
didsemver plugin cursor
didsemver plugin zed
didsemver plugin kilo
didsemver plugin hermes
didsemver plugin plugin
```

### Generated Files by Target

| Target | MCP Config | Hooks | Skills / Rules / Subagents |
| :--- | :--- | :--- | :--- |
| **`claude`** / **`plugin`** | `.mcp.json`, `.claude/settings.json` | `.claude/settings.json`, `hooks/hooks.json` (`SessionStart`, `PreToolUse`, `SubagentStart`, `SubagentStop`, `PreCompact`, `Stop`) | `CLAUDE.md`, `.claude-plugin/plugin.json`, `.claude/skills/didsemver-orchestrator/`, `.claude/agents/*.md` |
| **`antigravity`** (Gemini CLI / Antigravity) | `.antigravity/mcp.json`, `.agents/mcp_config.json` | `.antigravity/hooks.json`, `.agents/hooks.json` (`SessionStart`, `BeforeTool`, `PreCompress`, `AfterAgent`) | `AGENTS.md`, `GEMINI.md`, `.agents/plugins/didsemver/plugin.json`, `.agents/skills/*/SKILL.md`, `.agents/workflows/*.md` |
| **`codex`** | `.codex/config.toml` | `.codex/hooks.json` (`SessionStart`, `PreToolUse`, `PreCompact`, `SubagentStop`) | `.codex/skills/didsemver-orchestrator/` |
| **`cursor`** | `.cursor/mcp.json`, `.mcp.json` | `.cursor/hooks.json` (`preToolUse` with `failClosed: true`, `preCompact`, `subagentStop`) | `.cursor/rules/didsemver.mdc`, `.cursor/rules/didsemver-<rule_id>.mdc` (per K2 invariant), `.cursor/agents/*.md` |
| **`zed`** | `.zed/settings.json` (`context_servers.didsemver`) | — | — |
| **`kilo`** | — | — | `.kilocode/rules/didsemver.md` |
| **`hermes`** | — | — | `.hermes/didsemver.json` |

Every skill bundle (`didsemver-orchestrator`) also includes three bundled reference playbooks under `references/`: `mcp-cli.md`, `brownfield.md`, and `recovery.md`.

---

## Hook Gatekeeper Behavior

The installed hooks invoke `didsemver hook --cli <host> <hook_name>` and read tool-call payloads from `stdin`. When a violation is detected, the hook exits with code **`2`** (active block) and formats the response for the host CLI (`claude`, `antigravity`, `codex`, `cursor`, or `generic`):

- **Anti-Tamper Protection**: Blocks direct shell edits (`Bash` / `Write` / `Edit`) to `protected_gov_paths` (`.agent-gov/MANIFEST.lock`, `.agent-gov/LEDGER.jsonl`, `.agent-gov/trust/`, `.agent-gov/SUBAGENT_RECEIPTS/`, `.agent-gov/.keys/`, `.agent-gov/FILE_LEASES.json`, `.agent-gov/WATCHDOG_STATE.json`).
- **Multi-Session File Leases**: Blocks edits to files currently leased by another active `session_id` in `FILE_LEASES.json`.
- **Dangerous Bash Patterns**: Blocks destructive commands (`rm -rf`, `git push --force`, `git commit --no-verify`, `curl | sh`, etc.) configured in `security.dangerous_bash_patterns` and `security.extra_dangerous_bash_patterns`.
- **Secret Leak Prevention**: Scans proposed file writes against `security.secret_patterns` and `security.extra_secret_patterns`.
- **Context Compaction Protection**: On `PreCompact` / `PreCompress`, refreshes `.agent-gov/LEAN_INDEX.md` so post-compaction agents retain a `<400`-token architectural anchor.

---

## Running the MCP Server

Start the JSON-RPC 2.0 stdio server manually (or let your AI CLI launch it via `.mcp.json`):

```bash
didsemver mcp --root .
```

### Complete Catalog of 30 MCP Tools

| Category | Tool Name | Purpose |
| :--- | :--- | :--- |
| **Scan & Resolve** | `didsemver_scan` | Scan `.agent-gov/` + source AST; return Dual-Layer DID-SemVer, violations, and Merkle root. |
| | `didsemver_resolve` | Resolve a Layer-1 short SemVer or 6-char `gov_digest` to its Layer-2 full vector. |
| | `didsemver_narrate` | Translate any Dual-Layer DID-SemVer vector (or current project version) into polished human-readable release prose (`lang`: `en`/`id`, `mode`: `concise`/`narrative`). |
| | `didsemver_diff` | Compare live governance rules and source Merkle against `MANIFEST.lock`. |
| | `didsemver_blast_radius` | Compute transitive reverse-dependency blast radius for a `rule_id`. |
| **Gates & Compilation** | `didsemver_validate` | Read-only stage-gate evaluation (AST, stubs, K2, assertions) with zero mutation. |
| | `didsemver_compile_bump` | Run gatekeeper compilation, sign `MANIFEST.lock` with Ed25519, and append `LEDGER.jsonl`. |
| | `didsemver_promote_pipeline` | Progressively promote from current stage up to `target_stage` (`0x01-PRT`..`0x05-PRD`), optionally checking tasks and dispatching 3-role consensus. |
| | `didsemver_demote` | Demote governance stage to a lower stage with a mandatory audit `reason` in `LEDGER.jsonl`. |
| | `didsemver_verify_integrity` | Verify Ed25519 `MANIFEST.lock` signature and `LEDGER.jsonl` hash-chain integrity. |
| **Features & Specs** | `didsemver_list_features` | List all `FEAT_*` modules with lifecycle status, rule counts, and bound file metrics. |
| | `didsemver_add_feature` | Scaffold a new `FEAT_*` module with optional full spec bindings (`files`, `tests`, `symbols`, `verify_cmd`, `ears`, `potential_risk`). |
| | `didsemver_update_feature_spec` | Update an existing `FEAT_*` `SPECS.md` YAML block without manual file editing. |
| | `didsemver_add_rule` | Append a structured `[RULE: ...]` YAML block to an existing `FEAT_*` spec file. |
| | `didsemver_check_tasks` | Mark `[ ]` -> `[x]` in `FEAT_*/TASKS.md` and `SPECS.md` cleanly before `0x04-RCD`. |
| | `didsemver_deprecate_feature` | Mark a `FEAT_*` module as deprecated without breaking historical ledger records. |
| | `didsemver_remove_feature` | Archive or purge a `FEAT_*` module after checking reverse dependencies. |
| **Artifacts & Docs** | `didsemver_add_prd` | Create a Product Requirements Document (`PRD.md`). |
| | `didsemver_add_rfc` | Create a numbered RFC proposal (`RFC-NNN`). |
| | `didsemver_add_sop` | Create a numbered SOP/Runbook (`SOP-NNN`). |
| | `didsemver_add_adr` | Create a version-bound Architecture Decision Record (`ADR-NNN`). |
| | `didsemver_generate_docs` | Generate `docs/`, `llms.txt`, `llms-full.txt`, `.well-known/agent.json`, `CHANGELOG.md`, and `.agent-gov/LEAN_INDEX.md`. |
| **Adopt, Swarm & Safety** | `didsemver_adopt` | Retroactively adopt a brownfield codebase (`dry_run`, `use_subagents`, `runner_cmd`). |
| | `didsemver_dispatch_subagent` | Dispatch isolated ephemeral subagent(s) (`feature-implementer`, `verifier`, `security-auditor`) with watchdog circuit breaker and Ed25519 receipts. |
| | `didsemver_lease` | Manage multi-session file leases (`list`, `acquire`, `release`) with stale-lock auto-sweep. |
| | `didsemver_learn_invariant` | Record a recurring agent mistake as a permanent K2 invariant rule. |
| | `didsemver_doctor` | Diagnose and optionally repair governance anomalies (`fix`, `reset_baseline_feature`). |
| | `didsemver_capture_memory` | Capture secret-scrubbed memory snapshot and refresh `LEAN_INDEX.md`. |
| | `didsemver_telemetry_tail` | Read recent `TELEMETRY_LEDGER.jsonl` events. |
| | `didsemver_hook_gate` | Evaluate official CLI/Git hook against anti-tamper, file-lease, Conventional Commit, secret, and invariant gates. |

---

## The 9 Specialist Subagent Catalog

`didsemver plugin` generates role-scoped subagent definitions (with explicit tool allowlists/denylists where supported, such as `.claude/agents/*.md`):

| Agent ID | Role & Scope |
| :--- | :--- |
| `didsemver-orchestrator` | Master DID-SemVer `v0.1.0` orchestrator fluent in MCP tools, CLI commands, stage gates, worktree Git release order, and recovery playbooks. |
| `didsemver-feature-worker` | Ephemeral worker scoped strictly to one `FEAT_*` module in `.agent-gov/03_DOMAIN_TOPOLOGY/`. |
| `didsemver-security-auditor` | Read-only invariant, secret-leak, and K2 AST veto auditor (`Write`, `Edit`, `MultiEdit` disallowed). |
| `didsemver-verifier` | AST symbol verifier, real test assertion checker, and `verify.cmd` runner (`Write`, `Edit`, `MultiEdit` disallowed). |
| `didsemver-conflict-resolver` | Deterministic Git merge conflict resolver using invariant-wins strategy. |
| `didsemver-doc-synthesizer` | Synchronized `docs/` generator from `.agent-gov/` rules and signed receipts. |
| `didsemver-changelog-scribe` | Keep-a-Changelog 1.1.0 and Dual-Layer `RELEASE_NOTES.md` scribe. |
| `didsemver-devops-releaser` | Governed release, SemVer 2.0.0 tag, and worktree consensus swarm releaser. |
| `didsemver-brownfield-adopter` | Retroactively adopts an existing brownfield codebase using AST/Pygments discovery, baseline Merkle reset, and legacy debt quarantine. |
