# DID-SemVer

**Deterministic Dual-Layer Semantic Versioning, AST/Cryptographic Invariant Gates, Brownfield Adoption, and Multi-Agent Swarm Governance CLI (`v0.1.0`)**

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](pyproject.toml)
[![Version 0.1.0](https://img.shields.io/badge/version-0.1.0-green.svg)](CHANGELOG.md)

DID-SemVer is a deterministic governance compiler, lifecycle manager, and multi-agent control plane designed for both human engineers and autonomous AI coding agents. It binds software specifications, architectural invariants, static AST/lexer verification, execution evidence, and Git history into a cryptographically verifiable **Dual-Layer SemVer** vector backed by **Ed25519** signatures and a hash-chained audit ledger.

---

## Key Capabilities

- **Dual-Layer SemVer Compiler**: Pairs a human- and package-manager-friendly **Layer-1 short version** (`1.0.0-alpha.bf280f`, `1.0.0+bf280f`) with a **Layer-2 cryptographic vector** (`0x02-ALP.1-1.1.1.0.0+feat@[K1:...|K2:...|K3:...|TSK:...|ISS:...|GIT:...]~<ast_proof>`) that embeds stage, epoch, Meta-Kernel (`K1`), Invariants (`K2`), Feature Topology (`K3`), ticket/issue/git citations, and an 8-character Merkle/AST proof.
- **6-Stage Deterministic Gatekeeper (`0x00-DRF` → `0x05-PRD`)**: Enforces progressive quality, security, and verification gates across Draft, Prototype, Alpha, Beta, Release Candidate, and Production stages.
- **Universal AST & Pygments Analyzer**: Inspects Python via native `ast` (functions, classes, tautological assertions, stubs, skipped tests), Gherkin specs, and 500+ programming languages via Pygments lexers—with a fallback heuristic for custom or unknown DSLs.
- **Ed25519 Trust & Hash-Chained Audit Ledger**: Signs `.agent-gov/MANIFEST.lock` with Ed25519 project keys (`.agent-gov/.keys/` and `.agent-gov/trust/*.pub`) and records every state transition, stage promotion, or demotion in an append-only, hash-chained `.agent-gov/LEDGER.jsonl`.
- **30-Tool MCP JSON-RPC 2.0 Server**: Exposes the full governance lifecycle over stdio (`didsemver mcp`), including `didsemver_narrate`, `didsemver_promote_pipeline`, `didsemver_dispatch_subagent`, `didsemver_adopt`, `didsemver_hook_gate`, and `didsemver_learn_invariant`.
- **Deterministic NLG Narrator (`didsemver_narrate`)**: Translates any Dual-Layer DID-SemVer vector into natural-language release prose in English (`en`) or Indonesian (`id`), in `concise` or `narrative` mode, driven by `src/didsemver/resources/lexicon.yaml` and project-local `.agent-gov/lexicon.yaml` overrides.
- **Fully Parameterized `GovConfig`**: Centralizes all thresholds, regex rules, timeouts, and limits in typed Pydantic models (`SecurityConfig`, `SwarmConfig`, `AnalysisConfig`, `GitConfig`, `TelemetryConfig`, `NarratorConfig`) with zero magic numbers.
- **Jinja2 `.j2` Template Engine**: All generated governance specs, kernel files, ADRs, RFCs, SOPs, PRDs, Git hooks, changelogs, docs, and AI CLI plugin configs are rendered from `src/didsemver/resources/templates/*.j2`.
- **3-Role Consensus Swarm & Git Worktrees**: Orchestrates isolated `feature-implementer`, `security-auditor`, and `verifier` subagents in ephemeral capsules or Git worktrees, producing Ed25519-signed receipts.
- **Multi-Session Leases, Watchdog & Invariant Learner**: Prevents concurrent write collisions via TTL file leases (`FILE_LEASES.json`), trips a circuit breaker after repeated failures (`WATCHDOG_STATE.json`), and turns recurring agent mistakes into permanent `K2` invariant rules (`didsemver learn`).
- **Brownfield Adoption Engine (`didsemver adopt`)**: Retroactively onboards existing repositories via AST discovery, baseline Merkle resets, legacy debt quarantine (`LEGACY_DEBT.md`), and optional isolated adoption subagents.
- **AI CLI Plugin Ecosystem (`didsemver plugin`)**: One-command installation of MCP configs, official hooks, skills, workflows, and subagent catalogs for **Claude Code**, **Gemini CLI / Antigravity**, **Codex**, **Cursor**, **Kilo Code**, **Zed**, and **Hermes**.
- **24-bit TrueColor Canvas TUI (`didsemver tui`)**: Interactive terminal dashboard with DAG, Loop, SemVer, Blast Radius, and Agents views.

---

## Installation

DID-SemVer requires **Python 3.11+**.

```bash
# Install from source (editable for development)
pip install -e ".[dev]"

# Or standard install
pip install .
```

Verify the installation:

```bash
didsemver --version
# 0.1.0
```

---

## Quick Start

Initialize governance in a new or existing repository, validate gates, and compile a signed manifest:

```bash
# 1. Initialize .agent-gov/, Ed25519 keys, and CORE feature
didsemver init

# 2. (Optional) Retroactively adopt an existing brownfield repository
didsemver adopt

# 3. Run read-only gatekeeper validation
didsemver validate

# 4. Compile gates, sign MANIFEST.lock, and append LEDGER.jsonl
didsemver compile --stage 0x02-ALP

# 5. Verify Ed25519 signature and hash-chain integrity
didsemver verify

# 6. Install MCP, hooks, and skills for your AI coding CLI
didsemver plugin all
```

---

## Dual-Layer SemVer & The 6 Lifecycle Stages

### Layer-1 vs. Layer-2 Format

| Layer | Example | Purpose |
| :--- | :--- | :--- |
| **Layer-1 (Short)** | `1.2.0-beta.bf280f` or `1.2.0+bf280f` | Standard SemVer 2.0.0 compatible string for package managers, Git tags, and human reading. Includes stage pre-release (`draft`, `proto`, `alpha`, `beta`, `rc`, or omitted for `0x05-PRD`) and a 6-character SHA-256 `gov_digest`. |
| **Layer-2 (Vector)** | `0x03-BET.1-1.2.1.2.0+feat@[K1:...|K2:...|K3:...|TSK:...|ISS:...|GIT:...]~9a4c1e02` | Full cryptographic governance vector encoding `stage.epoch-k1.k2.major.minor.patch+label[!]@[citations]~ast_proof`. |

Use `didsemver resolve <short-or-digest>` or the `didsemver_resolve` MCP tool to map between Layer-1 and Layer-2 at any time.

### The 6 Governance Stages

`Stage.order` enforces strict monotonic progression (`0` through `5`) across the six lifecycle stages:

| Order | Code | Layer-1 Pre-release | Label | Primary Gate Requirements |
| :---: | :--- | :--- | :--- | :--- |
| `0` | `0x00-DRF` | `draft` | Draft | Valid `.agent-gov/` topology, spec parsing, zero dependency cycles (`K3`). |
| `1` | `0x01-PRT` | `proto` | Prototype | All `0x00-DRF` gates + bound `impl.files` exist and parse cleanly. |
| `2` | `0x02-ALP` | `alpha` | Alpha | All `0x01-PRT` gates + AST/Pygments security audit, zero unquarantined secrets, zero forbidden stubs (`todo!`, `NotImplementedError`), `K2` invariant enforcement. |
| `3` | `0x03-BET` | `beta` | Beta | All `0x02-ALP` gates + bound test files exist, zero tautological assertions or skipped tests, `verify.cmd` execution evidence passes. |
| `4` | `0x04-RCD` | `rc` | Release Candidate | All `0x03-BET` gates + all `TASKS.md` and `SPECS.md` checkboxes checked (`[x]`), 3-role Consensus Swarm verification receipts. |
| `5` | `0x05-PRD` | *(none)* | Production | All `0x04-RCD` gates + clean Git state, signed `MANIFEST.lock` & verified `LEDGER.jsonl` chain, immutable production tag readiness. |

Demotions (e.g., `0x04-RCD` → `0x03-BET`) are permitted via `didsemver demote --stage 0x03-BET --reason "..."` and require an explicit audit reason recorded in `LEDGER.jsonl`.

---

## Architecture & Governance Workspace

### Hexagonal Package Layout (`src/didsemver/`)

- `domain/`: Pure models (`DidSemVer`, `Stage`, `RuleNode`, `GovernanceSnapshot`), stage gates (`check_drf`..`check_prd`), Conventional Commits 1.0.0 parser, governance Markdown/YAML parser, NLG narrator, topology resolver, and port interfaces (`AnalyzerPort`, `GitPort`, `LedgerPort`, `SignerPort`).
- `application/`: Use-case orchestrators for `adopter/`, `diagnostics/` (`doctor`, `diff`, `blast-radius`, `export`), `doc_generator/`, `generator/` (features, ADRs, PRDs, RFCs, SOPs, rules), `hooks/gatekeeper/`, `learner/`, and `swarm/` (leases, consensus orchestrator, watchdog).
- `adapters/`: Infrastructure implementations for `analysis/` (Python AST, Gherkin, Pygments, secret scanner), `config/` (`GovConfig`), `git/` (worktrees, hooks, governed commits/tags/changelogs), `plugins/` (MCP & AI CLI catalog), `security/` (Merkle hasher, Ed25519 signing), and `telemetry/` (JSONL ledger, secret scrubbing, swarm logs).
- `entrypoints/`: Lazy-loading CLI (`cli/`), MCP JSON-RPC 2.0 stdio server (`mcp/`), and 24-bit TrueColor Canvas TUI (`tui/`).
- `resources/`: `lexicon.yaml`, `profiles.yaml`, `template_renderer.py`, and Jinja2 templates (`templates/**/*.j2`).
- `ui/`: Console output helpers, CI/NO_COLOR detection, and Rich panel renderers.

### `.agent-gov/` Workspace Layout

- `01_META_KERNEL/`: Kernel boot, execution DAG, ontology map, self-healing loop, task rules.
- `02_ARCH_INVARIANTS/`: Project-wide `K2` security, resilience, observability, and design-token invariants, plus `ADR/`, `RFC/`, `SOP/`, and `LEARNED_INVARIANTS.md`.
- `03_DOMAIN_TOPOLOGY/`: Modular `FEAT_*` directories containing `SPECS.md`, `TASKS.md`, `DESIGN.md`, `CONTRACT.md`, `EDGE_CASES.md`, `VERIFICATION_MATRIX.md`, and optional `PRD.md`.
- `MANIFEST.lock` & `LEDGER.jsonl`: Ed25519-signed lockfile and hash-chained governance event ledger.
- `TELEMETRY_LEDGER.jsonl`: Secret-scrubbed runtime telemetry for hook gates, subagents, and CLI events.
- `FILE_LEASES.json` & `WATCHDOG_STATE.json`: Multi-session concurrency leases and circuit breaker state.
- `SUBAGENT_RECEIPTS/`: Ed25519-signed receipts from isolated swarm workers.

---

## Parameterized Configuration (`GovConfig`)

Project behavior is configured in `.agent-gov/gov_config.yaml` (or defaults from `src/didsemver/adapters/config/gov_config.py`). All operational thresholds and patterns are parameterized across six sub-models:

| Sub-Config | Key Parameters |
| :--- | :--- |
| **`SecurityConfig`** | `secret_patterns`, `extra_secret_patterns`, `dangerous_bash_patterns`, `extra_dangerous_bash_patterns`, `disallowed_inline_flags` (`["-c", "-e", "--eval"]`) |
| **`SwarmConfig`** | `timeout_s` (`180`), `lease_ttl_s` (`300`), `watchdog_max_failures` (`3`), `max_workers` (`4`), `allowed_runners` (`["claude", "agy", "codex", "cursor-agent"]`), preview/prompt char caps |
| **`AnalysisConfig`** | `binary_sniff_bytes` (`4096`), `verify_default_timeout_s` (`60`), `max_debt_items` (`100`), `todo_markers`, `stub_markers`, `skip_test_decorators`, `exempt_stub_decorators`, `skip_test_calls`, `non_source_exts`, `test_dirs` |
| **`GitConfig`** | `command_timeout_s` (`20`), `log_limit` (`15`), `changelog_max_commits` (`50`), `changelog_max_releases` (`25`), `commit_header_max_chars` (`100`), `conventional_types`, `extra_conventional_types` |
| **`TelemetryConfig`** | `tail_limit` (`20`), `memory_list_limit` (`15`), `doc_preview_chars` (`100`), `doc_constraint_chars` (`80`), `slug_max_chars` (`48`) |
| **`NarratorConfig`** | `default_lang` (`"en"`), `default_mode` (`"narrative"`), `max_inline_items` (`2`), `include_rule_ids` (`true`), `lexicon_override_path` (`".agent-gov/lexicon.yaml"`), `custom_lexicon` |

Top-level `GovConfig` also defines `profile`, `ignore_dirs`, `max_file_bytes` (`512_000`), `allow_verify_cmds`, and `protected_gov_paths`.

---

## Deterministic NLG Narrator & `lexicon.yaml`

The Narrator (`didsemver_narrate`) converts any `DidSemVer` vector (or the current project state) into deterministic, seeded natural-language release prose:

- **Languages**: Built-in English (`en`) and Indonesian (`id`) lexicons in `src/didsemver/resources/lexicon.yaml`.
- **Modes**: `concise` (single-sentence summary with Merkle proof) and `narrative` (multi-sentence summary including feature scope, K3 specs, K2 invariants, ticket/branch/commit provenance, and execution evidence).
- **Deterministic Variant Selection**: Uses a SHA-256 hash of the vector + AST proof to pick phrasing variants consistently across repeated runs.
- **Customizability**: Override any stage intro, semantic verb, connector, or phrase template via `.agent-gov/lexicon.yaml` or `narrator.custom_lexicon` in `gov_config.yaml`.

---

## MCP Server (30 Tools)

Start the JSON-RPC 2.0 stdio server with `didsemver mcp`:

| Category | Tools |
| :--- | :--- |
| **Core & Compilation** | `didsemver_scan`, `didsemver_resolve`, `didsemver_validate`, `didsemver_compile_bump`, `didsemver_demote`, `didsemver_verify_integrity`, `didsemver_promote_pipeline` |
| **Diagnostics & Docs** | `didsemver_diff`, `didsemver_doctor`, `didsemver_blast_radius`, `didsemver_generate_docs`, `didsemver_narrate` |
| **Feature & Artifact Authoring** | `didsemver_list_features`, `didsemver_add_feature`, `didsemver_update_feature_spec`, `didsemver_add_rule`, `didsemver_check_tasks`, `didsemver_deprecate_feature`, `didsemver_remove_feature`, `didsemver_add_prd`, `didsemver_add_rfc`, `didsemver_add_sop`, `didsemver_add_adr` |
| **Swarm, Adoption & Safety** | `didsemver_adopt`, `didsemver_dispatch_subagent`, `didsemver_lease`, `didsemver_learn_invariant`, `didsemver_capture_memory`, `didsemver_telemetry_tail`, `didsemver_hook_gate` |

---

## AI CLI Plugin Ecosystem

Install official MCP configurations, hook gatekeepers, orchestrator skills, workflows, and subagent specs in one command:

```bash
didsemver plugin <target>
# Targets: antigravity | claude | codex | cursor | kilo | zed | hermes | plugin | all
```

| CLI / Editor | Installed Artifacts |
| :--- | :--- |
| **Claude Code** | `.claude-plugin/plugin.json`, `.claude/settings.json`, `hooks/hooks.json`, `.claude/skills/didsemver-orchestrator/`, `.claude/agents/*.md`, `CLAUDE.md`, `.mcp.json` |
| **Gemini CLI / Antigravity** | `.agents/plugins/didsemver/plugin.json`, `.antigravity/mcp.json`, `.agents/mcp_config.json`, `.antigravity/hooks.json`, `.agents/hooks.json`, `.agents/skills/`, `.agents/workflows/`, `AGENTS.md`, `GEMINI.md` |
| **Codex** | `.codex/config.toml`, `.codex/hooks.json`, `.codex/skills/didsemver-orchestrator/` |
| **Cursor** | `.cursor/mcp.json`, `.cursor/hooks.json`, `.cursor/rules/didsemver*.mdc`, `.cursor/agents/*.md`, `.mcp.json` |
| **Kilo Code / Zed / Hermes** | `.kilocode/rules/didsemver.md`, `.zed/settings.json`, `.hermes/didsemver.json` |

---

## CLI Command Reference

Run `didsemver --help` or `didsemver <command> --help` for full flags. Global options: `--root <path>`, `--json`, `-V/--version`.

- **Lifecycle & Compilation**: `init`, `validate`, `status`, `compile`, `promote`, `demote`, `resolve`, `verify`
- **Diagnostics & Docs**: `diff`, `blast-radius`, `doctor`, `export`, `changelog`, `docs`, `index`
- **Authoring**: `add-feature`, `list-features`, `deprecate-feature`, `remove-feature`, `add-rule`, `add-adr`, `add-prd`, `add-rfc`, `add-sop`
- **Swarm & Safety**: `adopt`, `dispatch`, `swarm`, `hook`, `lease`, `watchdog`, `learn`, `memory`, `telemetry`, `keys`
- **Control Plane & Interfaces**: `git`, `plugin`, `mcp`, `tui`

---

## Development & Testing

```bash
# Run the full unit test suite
PYTHONPATH=src python3 -m unittest discover -s tests -q

# Lint and type-check
ruff check src tests
mypy src
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for architecture rules, coding policies, and PR requirements.

---

## License

Licensed under the [Apache License, Version 2.0](LICENSE). Copyright 2026 DID-SemVer Maintainers.
