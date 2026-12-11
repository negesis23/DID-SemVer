---
title: "02. Brownfield Adoption"
description: Complete tutorial for retrofitting an existing codebase into DID-SemVer using dry-run discovery, subagent capsules, LEGACY_DEBT.md triage, baseline Merkle reset, and incremental paydown.
status: stable
owner: "@didsemver/docs-maintainers"
last_reviewed: 2026-12-11
tags: [tutorial, brownfield, adopt, legacy-debt]
---

# 02. Brownfield Adoption

Existing repositories rarely start with formal specifications, complete test suites, or zero `TODO` markers. **DID-SemVer** (`v0.1.0`) lets you adopt any existing multi-language codebase non-destructively—without halting daily deployments—using `didsemver adopt`.

This tutorial walks through discovery, dry-run inspection, subagent-assisted adoption, `LEGACY_DEBT.md` triage, baseline Merkle resets, and incremental debt paydown.

---

## Step 1: Preview Discovery with `--dry-run`

Run a read-only scan of your existing repository first:

```bash
didsemver adopt --dry-run --json
```

During discovery, DID-SemVer's Universal Dynamic Scanner:

1. **Sniffs binary vs. source files** across all non-ignored directories (`ignore_dirs` in `.agent-gov/config.yaml`, defaulting to `.git`, `.agent-gov`, `__pycache__`, `node_modules`, `.venv`, `venv`, `target`, `dist`, `build`).
2. **Extracts universal AST / Lexer symbols** using Python's `ast` module, Gherkin `.feature` parsing, and Pygments lexers across **500+ languages** (Go, Rust, TypeScript, Java, C/C++, Zig, Elixir, Ruby, etc.).
3. **Detects project profile & test runner**:
   - Infers `frontend`, `fullstack`, `web-api`, `ml-ai`, `cli`, or `generic` (override with `--profile <name>`).
   - Detects the native test runner (`pytest`, `npm test`, `vitest`, `jest`, `cargo test`, `go test`, `zig build test`, `mix test`, etc.).
4. **Groups source and test files into `FEAT_*` domain modules** and identifies pre-existing `TODO`/`FIXME` markers, stubs, skipped tests, and potential secret leaks.

No files are written during `--dry-run`. Review the JSON output to confirm the detected `profile`, `domains`, `test_runner`, and `debt_items`.

---

## Step 2: Run Full Adoption (`--agents` / `--worktree`)

Once the dry-run looks accurate, run full adoption. To dispatch the 3-role brownfield subagent capsules (`code-cartographer`, `spec-synthesizer`, `debt-auditor`) with Ed25519-signed receipts, pass `--agents`:

```bash
didsemver adopt --agents
```

If you want each brownfield subagent to execute in an isolated Git worktree, add `--worktree` (and optionally `--runner <cli>` from `allowed_runners`):

```bash
didsemver adopt --agents --worktree --runner claude
```

*(Via MCP, call `didsemver_adopt` with `use_subagents: true`.)*

### What `didsemver adopt` Creates

1. **Non-destructive `.agent-gov/` scaffolding**: Initializes `01_META_KERNEL/`, `02_ARCH_INVARIANTS/`, `config.yaml`, `.keys/`, `MANIFEST.lock`, `LEDGER.jsonl`, and `ADR-001`.
2. **Auto-populated `FEAT_*` specs**: Generates `FEAT_<DOMAIN>/SPECS.md` with discovered `impl.files`, `impl.tests`, `impl.symbols`, `verify.cmd`, and `ears:` requirements.
3. **Baseline Merkle Reset**: Sets `baseline_source_merkle` for each adopted feature so pre-existing code is established as the baseline rather than blocking `0x00-DRF`.
4. **Legacy Debt Quarantine (`.agent-gov/LEGACY_DEBT.md`)**: Captures pre-existing `TODO`/`FIXME` comments, stubs, or missing test assertions (capped at `analysis.max_debt_items`, default `100`) so `0x00-DRF` validates immediately.
5. **Signed Subagent Receipts**: When `--agents` is enabled, writes Ed25519-signed receipts under `.agent-gov/SUBAGENT_RECEIPTS/ADOPT/`.

Confirm the baseline passes `0x00-DRF`:

```bash
didsemver validate --stage 0x00-DRF --strict
didsemver list-features
```

---

## Step 3: Triage `.agent-gov/LEGACY_DEBT.md`

Open `.agent-gov/LEGACY_DEBT.md`. Every pre-existing issue is categorized so your team can prioritize remediation without blocking day-to-day feature work:

| Debt Category | Meaning | Remediation Action |
| :--- | :--- | :--- |
| `SECRET_LEAK` | Hardcoded credential or API key pattern detected in existing code | **Immediate**: Rotate credential, move to environment/secret manager, re-run `didsemver validate --stage 0x02-ALP`. |
| `IMPL_STUB` | Empty file, `NotImplementedError`, `todo!`, or `unimplemented!` | Implement real logic or remove dead stub before promoting the owning `FEAT_*` to `0x01-PRT`. |
| `IMPL_MARKER` | Pre-existing `TODO`, `FIXME`, `XXX`, or `HACK` comment | Convert into a tracked `TASKS.md` item or resolve inline before `0x01-PRT`. |
| `TEST_NO_ASSERTIONS` / `TEST_SKIPPED` | Test file lacks real assertions or uses `pytest.skip` / `it.skip` | Add real assertions or unskip before `0x02-ALP`. |

---

## Step 4: Baseline Merkle Reset Workflow

At `0x01-PRT`, DID-SemVer checks `NO_CODE_DELTA`—ensuring that a feature's code has actually progressed since its baseline was recorded.

If you reorganize files, rename a module, or adopt new generated code and need to re-anchor a feature's Merkle baseline without faking edits, use `didsemver doctor --reset-baseline`:

```bash
didsemver doctor --reset-baseline FEAT_AUTH
```

*(Via MCP, call `didsemver_doctor` with `reset_baseline_feature: "FEAT_AUTH"`.)*

To inspect any drift between live specs/source Merkle and the signed `MANIFEST.lock` at any time:

```bash
didsemver diff
```

---

## Step 5: Incremental Debt Paydown & Stage Promotion

Instead of trying to fix the entire repository in one massive PR, pay down debt **one `FEAT_*` module at a time**:

1. **Pick one feature** (e.g., `FEAT_PAYMENTS`) and resolve its entries in `LEGACY_DEBT.md`.
2. **Tighten its spec bindings** using `didsemver add-rule` or `didsemver_update_feature_spec` (via MCP) to attach exact `impl.symbols`, `impl.tests`, and `verify.cmd`.
3. **Validate incrementally**:
   ```bash
   didsemver validate --stage 0x01-PRT --strict
   didsemver validate --stage 0x02-ALP --strict
   didsemver validate --stage 0x03-BET --strict
   ```
4. **Promote when ready**:
   ```bash
   didsemver promote 0x03-BET
   ```
5. **Prevent regressions**: Install Git hooks (`didsemver git hooks`) and AI CLI hooks (`didsemver plugin all`) so new commits never introduce fresh `TODO`s, secret leaks, or unverified code.

---

## Next Steps

- Connect your AI coding assistant: [MCP & Multi-CLI Plugins](../02-guides/mcp-and-plugins.md).
- Wire strict gates into GitHub Actions / GitLab CI: [CI/CD Quality Gates](../02-guides/ci-cd-gates.md).
- Customize `todo_markers` or `non_source_exts` for your stack: [Custom Security & Analysis Rules](../02-guides/custom-security-and-analysis-rules.md).
