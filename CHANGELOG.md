# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-10

### Added
- **Hexagonal Package Architecture**: Modular `src/didsemver/` layout separating `domain/`, `application/`, `adapters/`, `entrypoints/`, `resources/`, `ui/`, and `container/` mixins.
- **Dual-Layer DID-SemVer Compiler**: Full lifecycle compilation across all 6 stages (`0x00-DRF`, `0x01-PRT`, `0x02-ALP`, `0x03-BET`, `0x04-RCD`, `0x05-PRD`), mapping Layer-1 short SemVer (`1.0.0-alpha.<digest>`) to Layer-2 cryptographic vectors, backed by Ed25519-signed `MANIFEST.lock` and hash-chained `LEDGER.jsonl`.
- **Deterministic NLG Narrator & Configurable Lexicon**: Added `narrate_version` (`src/didsemver/domain/narrator/`) and `src/didsemver/resources/lexicon.yaml` supporting English (`en`) and Indonesian (`id`) in `concise` and `narrative` modes, with project-level `.agent-gov/lexicon.yaml` and `NarratorConfig.custom_lexicon` overrides.
- **Fully Parameterized `GovConfig`**: Centralized all thresholds, patterns, timeouts, and limits into typed Pydantic models (`SecurityConfig`, `SwarmConfig`, `AnalysisConfig`, `GitConfig`, `TelemetryConfig`, `NarratorConfig`) in `src/didsemver/adapters/config/gov_config.py`, supporting extensible `extra_secret_patterns`, `extra_dangerous_bash_patterns`, `extra_todo_markers`, `extra_stub_markers`, `extra_non_source_exts`, and `extra_conventional_types`.
- **Complete Jinja2 `.j2` Template Engine**: Moved all generated governance specs, kernel files, ADRs, RFCs, SOPs, PRDs, Git hooks, changelogs, docs, and AI CLI plugin manifests into `src/didsemver/resources/templates/**/*.j2` rendered via `template_renderer.py`.
- **30-Tool MCP JSON-RPC 2.0 Server**: Full stdio MCP server (`didsemver mcp`) exposing 30 governance tools, including `didsemver_narrate`, `didsemver_promote_pipeline`, `didsemver_dispatch_subagent`, `didsemver_adopt`, `didsemver_hook_gate`, `didsemver_learn_invariant`, `didsemver_lease`, and `didsemver_telemetry_tail`.
- **Universal Dynamic Language Detector & AST/Pygments Analyzer**: Native Python `ast` and Gherkin analysis plus Pygments lexer support for 500+ languages and custom DSL fallback.
- **Mature Brownfield Adoption Engine (`didsemver adopt`)**: AST codebase discovery, baseline Merkle reset, legacy debt quarantine (`LEGACY_DEBT.md`), and isolated subagent adoption capsules.
- **3-Role Consensus Swarm & Safety Controls**: Ephemeral subagent capsules and Git worktree isolation (`feature-implementer`, `security-auditor`, `verifier`), multi-session TTL file leases (`FILE_LEASES.json`), Watchdog circuit breaker (`WATCHDOG_STATE.json`), and Failure-to-Invariant learner (`didsemver learn`).
- **Sovereign Git & Conventional Commits 1.0.0 Control Plane (`didsemver git`)**: Governed commits, tags, merges, worktrees, Git hooks, and automated `CHANGELOG.md` generation.
- **AI CLI Plugin Ecosystem (`didsemver plugin`)**: Official MCP, hook gatekeeper, skill, workflow, and subagent installers for Claude Code, Gemini CLI / Antigravity, Codex, Cursor, Kilo Code, Zed, and Hermes.
- **Lazy-Loading CLI & 24-bit TrueColor Canvas TUI**: `didsemver` / `python -m didsemver` with POSIX signal handling, strict `stdout`/`stderr` separation, and interactive `didsemver tui` dashboard (`dag`, `loop`, `semver`, `blast`, `agents`).
- **Enterprise Documentation & Root Governance**: Diátaxis documentation (`docs/`, `mkdocs.yml`, `llms.txt`, `.well-known/agent.json`) and root project files (`README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `GOVERNANCE.md`, `SUPPORT.md`, `MAINTAINERS.md`, `CODE_OF_CONDUCT.md`).

### Fixed
- **Stage Ordering (`Stage.order`)**: Fixed `StageOrderMixin.order` in `src/didsemver/domain/models/stage_order_mixin.py` to return deterministic monotonic indices (`0`..`5`) across `0x00-DRF` through `0x05-PRD`.
