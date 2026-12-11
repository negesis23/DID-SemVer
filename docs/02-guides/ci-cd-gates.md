---
title: CI/CD Quality Gates
description: Integrate read-only validation, strict compilation, stage promotion, cryptographic verification, and audit bundle exports into CI/CD pipelines.
status: stable
owner: "@didsemver/core-engineers"
last_reviewed: 2026-12-11
tags: [guides, ci, gates, exit-codes]
hide:
  - footer
---

# CI/CD Quality Gates

DID-SemVer separates **read-only gate evaluation** (`validate`, `status`, `diff`, `verify`) from **signed state transitions** (`compile`, `promote`, `demote`, `export`). This lets Pull Request workflows fail fast with zero file mutation while release pipelines compile Ed25519-signed manifests and attach verifiable audit bundles.

---

## Core CI/CD Commands

### 1. Read-Only Validation (`didsemver validate`)

Use `validate` on every Pull Request. It never modifies `MANIFEST.lock`, `LEDGER.jsonl`, or version strings:

```bash
didsemver validate --stage 0x02-ALP --strict --json
```

- `--stage STAGE`: Target stage to evaluate (`0x00-DRF`, `0x01-PRT`, `0x02-ALP`, `0x03-BET`, `0x04-RCD`, `0x05-PRD`).
- `--strict`: Exit with code `1` if any `BLOCKER` violation is found.
- `--json`: Emit machine-readable JSON for CI parsers and GitHub Step Summaries.

*(You can also run `didsemver status --stage <STAGE> --strict --json`, which is an alias for `validate`.)*

### 2. Compilation & Dry-Run (`didsemver compile`)

`compile` runs all gatekeeper checks for the target stage, computes the Dual-Layer DID-SemVer bump, signs `MANIFEST.lock` with Ed25519, and appends an entry to `LEDGER.jsonl`:

```bash
# Preview the next Dual-Layer version without writing files
didsemver compile --stage 0x03-BET --dry-run --json

# Compile and sign with an explicit SemVer bump override
didsemver compile --stage 0x03-BET --bump MINOR --strict
```

Flags:
- `--stage STAGE`: Target stage to compile toward.
- `--bump {MAJOR,MINOR,PATCH}`: Override automatic Conventional Commit SemVer bump calculation.
- `--strict`: Exit `1` if the gatekeeper reports any `BLOCKER` violation.
- `--dry-run`: Compute and display the next version without mutating `MANIFEST.lock` or `LEDGER.jsonl`.

### 3. Stage Promotion (`didsemver promote`)

`promote` advances the project to a target stage and compiles a newly signed `MANIFEST.lock`:

```bash
didsemver promote 0x03-BET
# Or using the flag alias:
didsemver promote --stage 0x03-BET --json
```

If an incident or regression requires stepping back to a lower stage, `demote` records a mandatory audit reason in `LEDGER.jsonl`:

```bash
didsemver demote 0x02-ALP --reason "Rollback after payment gateway timeout regression"
```

### 4. Cryptographic Integrity Verification (`didsemver verify`)

Run `verify` before any deployment artifact is promoted or published. It checks both the Ed25519 signature of `.agent-gov/MANIFEST.lock` and the SHA-256 hash chain of `.agent-gov/LEDGER.jsonl`:

```bash
didsemver verify --json
```

To also inspect whether live `.agent-gov/` specs or source files have drifted since the last signed `MANIFEST.lock`, run:

```bash
didsemver diff --json
```

### 5. Audit Bundle Export (`didsemver export`)

Generate a self-contained, **private-key-free** `.zip` archive containing governance specs, `MANIFEST.lock`, `LEDGER.jsonl`, `SUBAGENT_RECEIPTS/`, and public keys (`ed25519.pub`) for compliance and CI artifact retention:

```bash
didsemver export --output didsemver-audit.zip
```

Private keys (`.agent-gov/.keys/ed25519.key`) are strictly excluded from the archive.

---

## POSIX Exit Codes

CI pipelines and hook wrappers should branch on DID-SemVer's deterministic exit codes:

| Exit Code | Meaning | Typical Trigger |
| :---: | :--- | :--- |
| `0` | **Success** | Gatekeeper passed, signature verified, or dry-run succeeded. |
| `1` | **Gatekeeper / Runtime Failure** | `--strict` violation (`BLOCKER`), invalid signature, broken ledger chain, or parse error. |
| `2` | **Hook Gatekeeper Active Block** | `didsemver hook` blocked an anti-tamper violation, file-lease conflict, secret leak, or invalid Conventional Commit. |
| `130` | **Interrupted** | Process terminated via `SIGINT` / `SIGTERM`. |

---

## Example: GitHub Actions Workflow

Below is a production workflow separating Pull Request validation (`0x03-BET` with `--strict`) from main-branch verification and audit export:

```yaml
name: DID-SemVer Governance Gates

on:
  pull_request:
    branches: [main]
  push:
    branches: [main]

jobs:
  governance-gate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install didsemver
        run: pip install didsemver==0.1.0

      - name: Verify Ed25519 Manifest & Ledger Chain
        run: didsemver verify --json

      - name: Run Strict Beta Gatekeeper (AST + Secrets + Tests + verify.cmd)
        run: didsemver validate --stage 0x03-BET --strict --json

      - name: Export Private-Key-Free Audit Bundle
        if: always()
        run: didsemver export --output didsemver-audit.zip

      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: didsemver-audit
          path: didsemver-audit.zip
```

---

## Related Guides

- [Exit Codes & Gatekeeper Violation Catalog](../03-reference/exit-codes.md)
- [Sovereign Git & Conventional Releases](sovereign-git-releases.md)
- [Custom Security & Analysis Rules](custom-security-and-analysis-rules.md)
