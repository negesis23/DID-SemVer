---
title: How-To Guides
description: Operational guides for CI/CD gates, 30 MCP tools and multi-CLI plugins, sovereign Git releases, multi-agent swarms, NLG narrator, and custom security/analysis rules.
status: stable
owner: "@didsemver/docs-maintainers"
last_reviewed: 2026-12-11
tags: [guides, index]
hide:
  - footer
---

# How-To Guides

Task-oriented operational guides for integrating **DID-SemVer** (`v0.1.0`) into CI/CD pipelines, AI coding CLIs, Git release workflows, multi-agent swarms, and custom governance policies.

| Workflow | Guide | Key Topics |
| :--- | :--- | :--- |
| **Enforce AST, secret, and Ed25519 gates in CI** | [CI/CD Quality Gates](ci-cd-gates.md) | `validate`, `compile`, `promote`, `verify`, `export`, POSIX exit codes (`0`, `1`, `2`, `130`), GitHub Actions |
| **Connect AI CLIs via MCP & Hooks** | [MCP & Multi-CLI Plugins](mcp-and-plugins.md) | 30 MCP tools (`didsemver_narrate`), `didsemver plugin <target>`, Claude Code, Gemini CLI / Antigravity, Codex, Cursor, Zed, Kilo, Hermes |
| **Automate Governed Git Releases** | [Sovereign Git & Conventional Releases](sovereign-git-releases.md) | Conventional Commits 1.0.0, `git.extra_conventional_types`, Git hooks, `CHANGELOG.md` & `RELEASE_NOTES.md` NLG headers, `didsemver git release` |
| **Coordinate Parallel Agent Swarms** | [Swarm, Leases & Watchdog](swarm-and-worktrees.md) | 3-role consensus swarm, Git worktrees, TTY guard, TTL file leases, watchdog circuit breaker, `didsemver learn` |
| **Configure Deterministic Release Prose** | [Deterministic NLG Narrator & Lexicon](narrator-and-lexicon.md) | `DidSemVer.explain()`, `didsemver_narrate`, `en`/`id` languages, `concise`/`narrative` modes, `.agent-gov/lexicon.yaml`, `NarratorConfig` |
| **Tune Security & AST Analysis Rules** | [Custom Security & Analysis Rules](custom-security-and-analysis-rules.md) | `todo_markers`, `stub_markers`, custom secret regexes, `dangerous_bash_patterns`, `non_source_exts`, test patterns, `disallowed_inline_flags` |
