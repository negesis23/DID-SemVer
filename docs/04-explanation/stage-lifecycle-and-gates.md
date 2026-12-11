---
title: Stage Lifecycle & Gates
description: Comprehensive explanation of all 6 governance stages (0x00-DRF through 0x05-PRD), Stage.order, promotion/demotion semantics, and exact gate checks at each stage.
status: stable
owner: "@didsemver/core-engineers"
last_reviewed: 2026-12-11
tags: [explanation, stages, gates, lifecycle]
hide:
  - footer
---

# Stage Lifecycle & Gates

DID-SemVer enforces progressive software rigor through six ordered governance stages defined in `src/didsemver/domain/models/stage.py`. Every release and governance compilation targets a specific `Stage`, and all gates up to and including that stage must pass before promotion succeeds.

```mermaid
stateDiagram-v2
    [*] --> DRF: "0x00-DRF (order=0)"
    DRF --> PRT: "0x01-PRT (order=1)"
    PRT --> ALP: "0x02-ALP (order=2)"
    ALP --> BET: "0x03-BET (order=3)"
    BET --> RCD: "0x04-RCD (order=4)"
    RCD --> PRD: "0x05-PRD (order=5)"
    PRD --> BET: "Demote (manual)"
    RCD --> ALP: "Demote (manual)"
```

## The 6 Governance Stages & `Stage.order`

`Stage` is a `(StageOrderMixin, StageLabelMixin, StageCodeMixin, StageFromCodeMixin, str, Enum)` model with six members:

| Enum | Code (`Stage.value`) | `Stage.order` | `Stage.label` | Layer-1 Slug | Primary Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `Stage.DRF` | `0x00-DRF` | `0` | `Draft` | `draft` | Validated specifications, DAG, and ledger integrity |
| `Stage.PRT` | `0x01-PRT` | `1` | `Prototype` | `proto` | Code & test bindings, zero stubs, real symbol presence |
| `Stage.ALP` | `0x02-ALP` | `2` | `Alpha` | `alpha` | Security, secret scanning, `K2` invariants, and test assertions |
| `Stage.BET` | `0x03-BET` | `3` | `Beta` | `beta` | Subprocess execution of allowlisted `verify.cmd` suites |
| `Stage.RCD` | `0x04-RCD` | `4` | `Release Candidate` | `rc` | 100% task completion and 3/3 Ed25519 subagent consensus |
| `Stage.PRD` | `0x05-PRD` | `5` | `Production Immutable` | *(none)* | Sealed `MANIFEST.lock` and non-empty signed `LEDGER.jsonl` |

### Cumulative Gate Execution (`run_gates`)

In `src/didsemver/domain/gates/run_gates.py`, gates execute **cumulatively** based on `Stage.order`:

```python
for st, fn in checks:
    if ctx.target_stage.order >= st.order:
        all_v.extend(fn(ctx))
```

Promoting to `0x03-BET` therefore runs `_check_drf`, `_check_prt`, `_check_alp`, and `_check_bet` in sequence. A failure in an earlier stage blocks all higher stages.

## Promotion & Demotion Semantics

`compile_and_bump()` (`src/didsemver/domain/compiler/compile_and_bump.py`) governs stage transitions:

- **Promotion (`promote_stage`)**:
  1. `scan_governance(project_root, target_stage=promote_stage)` runs all cumulative gates up to `promote_stage`.
  2. If `not snap.gatekeeper_passed`, promotion is **blocked**: `.agent-gov/VIOLATIONS.md` is written (unless `dry_run=True`), and `compile_and_bump()` returns early without bumping the version or updating `MANIFEST.lock`.
  3. If all gates pass and `promote_stage.order > ver.stage.order`, `ver.stage` advances to `promote_stage`, the SemVer triplet bumps, `VIOLATIONS.md` is removed if present, and a new Ed25519-signed `MANIFEST.lock`, `LEDGER.jsonl` entry, `VERSION_LEDGER.md` entry, and `AGENT_CARD.json` are written.
- **Demotion (`demote_stage`)**:
  - When `demote_stage` is supplied and `demote_stage.order < ver.stage.order`, the transition is permitted immediately (even if higher-stage gates would fail), `ver.stage` is lowered to `demote_stage`, and a `STAGE_DEMOTED` telemetry event is recorded with `demote_reason`.

## Exact Gate Checks by Stage

### `0x00-DRF` — Draft (`_check_drf`)

Validates specification syntax, dependency graph hygiene, profile completeness, and cryptographic baseline:

- **`spec_violations`**: Includes any YAML/Markdown parse errors from `parse_governance_markdown`.
- **`EARS_SYNTAX_INVALID`**: Every `ears` requirement must match `WHEN ... THE SYSTEM SHALL ...`.
- **`RISK_INVALID_LEVEL`**: Every `potential_risk` entry must use `LOW`, `MEDIUM`, `HIGH`, or `CRITICAL`.
- **`REF_DANGLING` / `REF_DEPRECATED`**: Every `depends` reference must resolve to a known rule ID (warning if the target feature is inactive/deprecated).
- **Dependency Cycles (`_detect_dep_cycles`)**: Rejects circular `depends` chains across active rules.
- **`FEATURE_FILE_MISSING`**: Verifies every active `K3_DOMAIN` feature contains all `required_files` defined by the active profile in `profiles.yaml`.
- **`MANIFEST_TAMPERED`**: Fails if an existing `.agent-gov/MANIFEST.lock` fails Ed25519 verification.
- **`LEDGER_BROKEN`**: Runs `verify_chain(ctx.root)` across `.agent-gov/LEDGER.jsonl` to ensure hash-chain integrity.

### `0x01-PRT` — Prototype (`_check_prt`)

Validates that active `K3_DOMAIN` specifications are bound to real, non-stubbed code:

- **`IMPL_UNBOUND`**: Rules ending in `-01.1` or declaring `impl.symbols` / `impl.tests` must declare `impl.files`.
- **`PATH_TRAVERSAL` / `FILE_TOO_LARGE` / `IMPL_MISSING`**: Bound `impl.files` and `impl.tests` must stay inside `project_root`, remain within `cfg.max_file_bytes` (default `512_000`), and exist on disk.
- **`IMPL_SYNTAX` / `IMPL_STUB` / `IMPL_MARKER`**: Invokes `analyze_source_file()` on every bound file; rejects syntax errors, empty/unimplemented stubs, and unresolved `TODO`/`FIXME`/`XXX`/`HACK` markers.
- **`SYMBOL_MISSING`**: Verifies every symbol in `impl.symbols` (or its unqualified leaf name) is present in `audit.symbols_found`.
- **`NO_CODE_DELTA`**: If `baseline_source_merkle` was recorded at `add-feature` time, verifies `ctx.source_merkle != base`.

### `0x02-ALP` — Alpha (`_check_alp`)

Validates test quality, repository-wide secret hygiene, `K2` architectural invariants, and high-risk mitigations:

- **`TEST_TAUTOLOGY` / `TEST_SKIPPED` / `TEST_NO_ASSERTIONS`**: Bound test files must have `real_assertions >= 1`, zero tautologies (`assert True`), and zero skipped tests.
- **`SECRET_LEAK`**: Scans all bound files and all `iter_source_files()` across the repository via `scan_secrets()`.
- **`INV_SECRET` / `INV_FORBID` / `REGEX_INVALID`**: Evaluates every `K2_INVARIANT` `forbid` clause (`secrets`, `call`, `term`, `pattern`) against `stripped_code` (for source files) or raw spec text (for spec files), respecting `paths` and `exclude_paths` globs.
- **`INV_REQUIRE`**: Evaluates `K2_INVARIANT` `require` clauses (`when_term` -> `then_term`) across matching spec files.
- **`RISK_UNMITIGATED`**: Any `HIGH` or `CRITICAL` `potential_risk` must declare a non-empty `mitigation` or `verification`.

### `0x03-BET` — Beta (`_check_bet`)

Executes declarative verification commands in an isolated subprocess without shell interpolation:

- **`VERIFY_CMD_MISSING`**: Rules ending in `-01.1` must define `verify.cmd`.
- **`VERIFY_CMD_DISALLOWED`**: Rejects shell metacharacters (`_SHELL_META_RE`), malformed `shlex` quoting, binaries outside `cfg.allow_verify_cmds`, and inline eval flags (`-c`, `-e`, `--eval`) on `python`, `python3`, `node`, or `npx`.
- **`VERIFY_FAILED`**: Executes `subprocess.run(parts, cwd=ctx.root, ...)` with `verify.timeout_s` (or `cfg.analysis.verify_default_timeout_s`, default `60s`). Records `ExecEvidence(cmd, exit_code, duration_ms, output_sha256)` on `ctx.evidence` and fails if `returncode != 0`, timeout, or `OSError`.

### `0x04-RCD` — Release Candidate (`_check_rcd`)

Validates checklist completion and multi-agent cryptographic consensus:

- **`CHECKBOX_INCOMPLETE`**: Every active rule with checkboxes (`checkboxes_total > 0`) must have `checkboxes_done == checkboxes_total` (`100%` `[x]`).
- **`CONSENSUS_MISSING`**: Scans `.agent-gov/SUBAGENT_RECEIPTS/SUB-<feature_slug>-*.json` and verifies Ed25519 signatures (`verify_text`) for receipts with `status == "COMPLETED"`. Requires at least `3` distinct signed subagent roles per active feature.

### `0x05-PRD` — Production Immutable (`_check_prd`)

Final production lock verification:

- **`MANIFEST_REQUIRED`**: `ctx.manifest_state` must equal `"valid"` (an intact, Ed25519-signed `.agent-gov/MANIFEST.lock`).
- **`LEDGER_EMPTY`**: `.agent-gov/LEDGER.jsonl` must exist and contain at least one non-empty entry.
