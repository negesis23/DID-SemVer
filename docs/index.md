---
title: Home
description: Enterprise documentation for DID-SemVer deterministic governance, AST gates, brownfield adoption, and multi-agent swarms.
status: stable
owner: "@didsemver/docs-maintainers"
last_reviewed: 2026-12-11
tags: [home, overview]
hide:
  - footer
---

# DID-SemVer Documentation (`v0.1.0`)

**DID-SemVer** (`v0.1.0`) is an evidence-based governance compiler, lifecycle manager, and sovereign Git control plane built for both human engineering teams and autonomous AI coding agents. Instead of relying on self-reported status checks or unverified Markdown prose, DID-SemVer binds product specifications directly to source-code AST symbols, real test assertions, cryptographic Ed25519 signatures, and a deterministic Natural Language Generation (NLG) Narrator.

!!! warning "Anti-Tamper Trust Boundary"
    Never edit `.agent-gov/MANIFEST.lock`, `.agent-gov/LEDGER.jsonl`, `.agent-gov/trust/`, or `.agent-gov/SUBAGENT_RECEIPTS/` manually. Official CLI and Git hooks enforce Exit Code `2` on direct mutations.

---

## Core Architecture Overview

DID-SemVer is structured around a **Hexagonal (Ports & Adapters)** core that separates pure domain logic from filesystem, Git, AST/Pygments, and AI CLI adapters:

1. **Dual-Layer Versioning (`Layer 1` + `Layer 2`)**:
   - **Layer 1 (Human-Friendly SemVer)**: Standard `MAJOR.MINOR.PATCH[-STAGE]` string (e.g., `0.1.0-0x02-ALP` or `1.0.0`) compatible with Git tags, package managers, and `CHANGELOG.md`.
   - **Layer 2 (Full Governance Vector)**: A deterministic 11-segment vector encoding Meta-Kernel version (`K1`), Architectural Invariants (`K2`), Domain Topology (`K3`), Stage (`0x00-DRF`..`0x05-PRD`), Semantic label (`feat`, `fix`, `sec`, etc.), ticket/branch/commit provenance, and an AST/Spec Merkle proof (`ast_proof`). Resolve any Layer-1 version or 6-character `gov_digest` back to its full Layer-2 vector with `didsemver resolve <query>`.
2. **Cryptographic Trust Plane**:
   - `.agent-gov/MANIFEST.lock` is signed with **Ed25519** (`.agent-gov/.keys/ed25519.key` / `ed25519.pub`).
   - `.agent-gov/LEDGER.jsonl` records every compilation, promotion, demotion, and release in an append-only SHA-256 hash chain.
3. **Universal Language & AST Gatekeeper**:
   - Native Python `ast` + Gherkin `.feature` parser + **Pygments** universal lexer covering 500+ languages and custom DSLs.
   - Detects empty stubs, `TODO`/`FIXME` markers, hardcoded API keys/secrets, test tautologies, skipped tests, and missing AST symbols before code can promote.
4. **Multi-Agent Swarm, Leases & Hook Gatekeeper**:
   - Coordinates parallel AI agents (`claude`, `agy`, `codex`, `cursor-agent`) using isolated Git worktrees, TTL file leases (`FILE_LEASES.json`), a watchdog circuit breaker (`WATCHDOG_STATE.json`), and **30** JSON-RPC 2.0 MCP tools.
5. **Deterministic NLG Narrator**:
   - Translates any Dual-Layer DID-SemVer vector into natural English (`en`) or Indonesian (`id`) release prose (`concise` or `narrative` mode) via `DidSemVer.explain()` and `didsemver_narrate`, powering `CHANGELOG.md` and `RELEASE_NOTES.md`.

---

## The Six Lifecycle Stages (`0x00-DRF` .. `0x05-PRD`)

Every governed repository progresses through six monotonically ordered stages. Each stage enforces all checks from prior stages plus its own strict gatekeeper invariants:

| Stage Code | Label | Key Gatekeeper Requirements | Typical Command |
| :--- | :--- | :--- | :--- |
| `0x00-DRF` | **Draft** | Valid YAML frontmatter & `[RULE: ...]` blocks, valid `WHEN ... THE SYSTEM SHALL ...` EARS syntax, valid `potential_risk` levels (`LOW`/`MEDIUM`/`HIGH`/`CRITICAL`), no dangling/cyclic dependencies, profile-required `FEAT_*` files present, intact `MANIFEST.lock` & `LEDGER.jsonl`. | `didsemver validate --stage 0x00-DRF --strict` |
| `0x01-PRT` | **Prototype** | `impl.files` declared and present on disk, no path traversal or oversized files (`max_file_bytes`), zero syntax errors, zero stubs (`NotImplementedError`, `todo!`, `unimplemented!`), zero `TODO`/`FIXME` markers, all `impl.symbols` found in AST/Lexer, and non-zero source Merkle delta vs. feature baseline. | `didsemver promote 0x01-PRT` |
| `0x02-ALP` | **Alpha** | Zero hardcoded secrets (`SECRET_LEAK` / `INV_SECRET`), all K2 `forbid` and `require` invariants satisfied, bound `impl.tests` contain `>= 1` real assertion (no tautologies like `assert True`, no `pytest.skip`/`it.skip`), and all `HIGH`/`CRITICAL` risks have explicit `mitigation` or `verification`. | `didsemver promote 0x02-ALP` |
| `0x03-BET` | **Beta** | `verify.cmd` declared on primary `*-01.1` rules, command binary in `allow_verify_cmds`, zero shell metacharacters or disallowed inline flags (`-c`, `-e`, `--eval`), and `verify.cmd` executes with exit code `0` within timeout, producing SHA-256 `ExecEvidence`. | `didsemver promote 0x03-BET` |
| `0x04-RCD` | **Release Candidate** | All Markdown checkboxes (`[ ]` -> `[x]`) completed across `TASKS.md` and `SPECS.md`, plus **3/3 Ed25519-signed `COMPLETED` subagent receipts** (`feature-implementer`, `security-auditor`, `verifier`) in `.agent-gov/SUBAGENT_RECEIPTS/` for every active feature. | `didsemver swarm --worktree && didsemver promote 0x04-RCD` |
| `0x05-PRD` | **Production** | Valid Ed25519-signed `MANIFEST.lock` and non-empty hash-chained `LEDGER.jsonl` verified prior to immutable production release tagging. | `didsemver promote 0x05-PRD` |

---

## 60-Second Quickstart

### Greenfield Project

```bash
# 1. Initialize .agent-gov/, Ed25519 keys, and profile invariants
didsemver init --profile web-api

# 2. Scaffold a feature module and bind real code + tests
didsemver add-feature BILLING
didsemver add-rule \
  --feature BILLING \
  --id BILL-02.1 \
  --title "Idempotent Charge" \
  --files src/billing/service.py \
  --tests tests/test_billing.py \
  --symbols charge \
  --verify-cmd "pytest -q"

# 3. Validate, promote, and verify cryptographic integrity
didsemver validate --stage 0x01-PRT --strict
didsemver promote 0x01-PRT
didsemver verify --json
```

### Brownfield Project

```bash
# 1. Preview discovered domains, language profile, test runner, and legacy debt
didsemver adopt --dry-run --json

# 2. Adopt non-destructively (generates FEAT_* specs + LEGACY_DEBT.md + baseline Merkle)
didsemver adopt --agents
```

---

## Navigation Guide (Diátaxis)

- **Tutorials (Learn by Doing)**:
  - [01. Greenfield Setup](01-tutorials/01-greenfield-setup.md) — End-to-end walkthrough from `didsemver init` through all 6 stages (`0x00-DRF` -> `0x05-PRD`), PRD/RFC/ADR/SOP creation, consensus swarm, and sovereign Git release.
  - [02. Brownfield Adoption](01-tutorials/02-brownfield-adoption.md) — Retrofitting an existing codebase with `didsemver adopt --dry-run`, subagent capsules, `LEGACY_DEBT.md` triage, and incremental paydown.
- **How-To Guides (Operational Workflows)**:
  - [Guides Hub](02-guides/index.md)
  - [CI/CD Quality Gates](02-guides/ci-cd-gates.md)
  - [MCP & Multi-CLI Plugins (30 Tools)](02-guides/mcp-and-plugins.md)
  - [Sovereign Git & Conventional Releases](02-guides/sovereign-git-releases.md)
  - [Swarm, Leases & Watchdog](02-guides/swarm-and-worktrees.md)
  - [Deterministic NLG Narrator & Lexicon](02-guides/narrator-and-lexicon.md)
  - [Custom Security & Analysis Rules](02-guides/custom-security-and-analysis-rules.md)
- **Reference (Exact Specifications)**:
  - [CLI Commands](03-reference/cli/index.md)
  - [MCP Tools (30 Tools)](03-reference/mcp-tools.md)
  - [Configuration & Profiles](03-reference/configuration.md)
  - [Exit Codes & Violations](03-reference/exit-codes.md)
- **Explanation & Governance**:
  - [Hexagonal Architecture](04-explanation/hexagonal-architecture.md)
  - [Dual-Layer DID-SemVer](04-explanation/dual-layer-semver.md)
  - [Universal AST & Stage Gates](04-explanation/universal-ast-and-gates.md)
