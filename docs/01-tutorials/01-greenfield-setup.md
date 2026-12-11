---
title: "01. Greenfield Setup"
description: End-to-end tutorial from didsemver init through all six stage gates (0x00-DRF to 0x05-PRD), governance artifacts, AST bindings, consensus swarm, and sovereign Git release.
status: stable
owner: "@didsemver/docs-maintainers"
last_reviewed: 2026-12-11
tags: [tutorial, greenfield, stages, swarm, release]
---

# 01. Greenfield Setup (`0x00-DRF` -> `0x05-PRD`)

In this tutorial you will take a brand-new repository from zero governance to a cryptographically sealed `0x05-PRD` production release. Along the way you will create governance artifacts (PRD, RFC, ADR, SOP), bind source code and tests to AST-verified rules, pass all six stage gates (`0x00-DRF` through `0x05-PRD`), run the 3-role consensus swarm, and publish a sovereign Git release.

## Prerequisites

- Python `>= 3.10` with `didsemver` (`v0.1.0`) installed on your `PATH`.
- `git` initialized in your project directory (`git init`).
- A test runner such as `pytest` available in your environment.

---

## Step 1: Initialize `.agent-gov/` (`0x00-DRF`)

Create a project directory, initialize Git, and bootstrap DID-SemVer with the `web-api` profile:

```bash
mkdir billing-service && cd billing-service
git init
didsemver init --profile web-api
```

`didsemver init` scaffolds the complete governance workspace:

- `.agent-gov/config.yaml`: Project configuration (`profile: web-api`, security patterns, analysis rules, narrator settings).
- `.agent-gov/01_META_KERNEL/`: Kernel boot rules (`KERNEL_BOOT.md`, `TASK_RULES.md`, `EXECUTION_DAG.md`, `ONTOLOGY_MAP.md`, `SELF_HEALING_LOOP.md`).
- `.agent-gov/02_ARCH_INVARIANTS/`: Profile-specific K2 invariants (`SEC_ZERO_TRUST.md`, `NET_RESILIENCE.md`, `INV_OBSERVABILITY_AND_DETERMINISM.md`, `INV_SECRETS_AND_SAFETY.md`).
- `.agent-gov/03_DOMAIN_TOPOLOGY/FEAT_CORE/`: Default core feature module.
- `.agent-gov/.keys/ed25519.key` and `ed25519.pub`: Asymmetric signing keypair.
- `.agent-gov/MANIFEST.lock` and `.agent-gov/LEDGER.jsonl`: Signed manifest and hash-chained audit ledger.

Verify that the initial `0x00-DRF` draft baseline is healthy:

```bash
didsemver validate --stage 0x00-DRF --strict
```

---

## Step 2: Author Governance Artifacts (PRD, RFC, ADR, SOP)

Before writing feature code, capture product intent, design proposals, architectural decisions, and operational runbooks directly under `.agent-gov/`:

```bash
# Product Requirements Document
didsemver add-prd "Idempotent Billing API" \
  --feature BILLING \
  --problem "Duplicate webhook retries can double-charge customers." \
  --users "Platform API consumers" \
  --metrics "0 duplicate charges per 1M requests"

# Request for Comments
didsemver add-rfc "Idempotency Key Storage" \
  --summary "Persist idempotency keys with deterministic state transitions." \
  --motivation "Prevent race conditions under concurrent retries." \
  --proposal "Store keyed charge receipts in an atomic transaction log." \
  --status accepted

# Architecture Decision Record
didsemver add-adr "Use Deterministic Idempotency Keys" \
  --context "Payment gateways retry failed HTTP responses." \
  --decision "Require an explicit idempotency_key on every charge call." \
  --consequences "Callers must supply a unique key per logical operation."

# Standard Operating Procedure / Runbook
didsemver add-sop "Idempotency Store Recovery" \
  --trigger "Circuit breaker opens or ledger checksum mismatch occurs." \
  --steps "Run didsemver verify --json" "Inspect LEDGER.jsonl" "Run didsemver doctor" \
  --rollback "Demote stage to 0x03-BET with audit reason."
```

These commands generate numbered documents (`RFC-001`, `ADR-001`, `SOP-001`) and `PRD.md` without manual boilerplate.

---

## Step 3: Scaffold `FEAT_BILLING` and Bind AST Symbols (`0x01-PRT`)

Scaffold the `BILLING` feature module:

```bash
didsemver add-feature BILLING
```

This creates `.agent-gov/03_DOMAIN_TOPOLOGY/FEAT_BILLING/` containing the `web-api` profile's required files: `SPECS.md`, `API_CONTRACT.md`, `EDGE_CASES.md`, and `VERIFICATION_MATRIX.md` (plus `TASKS.md`), and records `baseline_source_merkle` in `features.json`.

Now write real implementation code in `src/billing/service.py` and a real test in `tests/test_billing.py`:

```python
# src/billing/service.py
from typing import Dict


class ChargeRegistry:
    def __init__(self) -> None:
        self._records: Dict[str, int] = {}

    def charge(self, idempotency_key: str, amount_cents: int) -> int:
        if amount_cents <= 0:
            raise ValueError("amount_cents must be positive")
        if idempotency_key in self._records:
            return self._records[idempotency_key]
        self._records[idempotency_key] = amount_cents
        return amount_cents
```

```python
# tests/test_billing.py
from src.billing.service import ChargeRegistry


def test_idempotent_charge():
    registry = ChargeRegistry()
    first = registry.charge("key-123", 2500)
    second = registry.charge("key-123", 2500)
    assert first == 2500
    assert second == 2500
```

Bind the files, AST symbol (`charge`), and `verify.cmd` to a rule in `FEAT_BILLING`:

```bash
didsemver add-rule \
  --feature BILLING \
  --id BILL-02.1 \
  --title "Idempotent Charge" \
  --target "Guarantee single execution per idempotency key" \
  --files src/billing/service.py \
  --tests tests/test_billing.py \
  --symbols charge \
  --verify-cmd "pytest -q" \
  --risk "HIGH: Duplicate charge on concurrent retry; mitigation: atomic key lookup"
```

### Promote to `0x01-PRT` (Prototype)

At `0x01-PRT`, DID-SemVer verifies that:

- Bound `impl.files` and `impl.tests` exist on disk and are within `max_file_bytes`.
- Zero syntax errors, stubs (`NotImplementedError`, `todo!`), or `TODO`/`FIXME` markers exist.
- Every symbol in `impl.symbols` (`charge`) is present in the Python AST.
- The repository `source_merkle` has changed since `add-feature` (`NO_CODE_DELTA` check).

```bash
didsemver validate --stage 0x01-PRT --strict
didsemver promote 0x01-PRT
```

---

## Step 4: Pass Security & Assertion Audits (`0x02-ALP`)

At `0x02-ALP` (Alpha), the gatekeeper enforces:

- **Secret Scanning**: Zero hardcoded API keys, tokens, or private key blocks (`SECRET_LEAK`, `INV_SECRET`).
- **K2 Architectural Invariants**: All `forbid` and `require` clauses across `.agent-gov/02_ARCH_INVARIANTS/` pass.
- **Test Assertion Quality**: Every bound test file has at least one real assertion (`TEST_NO_ASSERTIONS`), zero tautologies (`assert True`), and zero skipped tests (`pytest.skip`, `xfail`).
- **Risk Mitigation**: Any `HIGH` or `CRITICAL` `potential_risk` has an explicit `mitigation` or `verification`.

Run validation and promote to Alpha:

```bash
didsemver validate --stage 0x02-ALP --strict
didsemver promote 0x02-ALP
```

---

## Step 5: Execute Real Verification Commands (`0x03-BET`)

At `0x03-BET` (Beta), DID-SemVer executes every rule's `verify.cmd` (validated against `allow_verify_cmds` with shell metacharacters and inline flags `-c`, `-e`, `--eval` blocked) and records SHA-256 `ExecEvidence` in `MANIFEST.lock` and `LEDGER.jsonl`.

```bash
didsemver validate --stage 0x03-BET --strict
didsemver promote 0x03-BET
```

Inspect the signed state and diff against `MANIFEST.lock`:

```bash
didsemver diff
didsemver verify --json
```

---

## Step 6: Run Consensus Swarm & Promote to Release Candidate (`0x04-RCD`)

At `0x04-RCD`, two strict gates apply:

1. **All Checkboxes Completed**: Every `- [ ]` task in `FEAT_*/TASKS.md` and `FEAT_*/SPECS.md` must be checked (`- [x]`).
2. **3/3 Consensus Receipts**: Each active `FEAT_*` module requires Ed25519-signed `COMPLETED` receipts from all three specialist roles (`feature-implementer`, `security-auditor`, `verifier`) in `.agent-gov/SUBAGENT_RECEIPTS/`.

Mark tasks complete and run the 3-role consensus swarm in isolated Git worktrees:

```bash
# Ensure working tree changes are committed before worktree swarm
didsemver git hooks
didsemver git commit --message "feat(billing): implement idempotent charge registry"

# Run 3-role consensus swarm with isolated Git worktrees
didsemver swarm --worktree

# Validate and promote to 0x04-RCD
didsemver validate --stage 0x04-RCD --strict
didsemver promote 0x04-RCD
```

*(If you are orchestrating via MCP, `didsemver_check_tasks` marks checkboxes and `didsemver_promote_pipeline` with `dispatch_consensus: true` automates progressive promotion.)*

---

## Step 7: Seal Production Release & Sovereign Git Tag (`0x05-PRD`)

At `0x05-PRD`, DID-SemVer verifies that `MANIFEST.lock` has a valid Ed25519 signature and `LEDGER.jsonl` has a non-empty, unbroken SHA-256 hash chain:

```bash
didsemver promote 0x05-PRD
```

Finally, generate `CHANGELOG.md`, `RELEASE_NOTES.md` (with NLG narrative header), and execute a governed Git release tag:

```bash
didsemver changelog
didsemver git release --stage 0x05-PRD
```

Verify the final cryptographic state:

```bash
didsemver verify --json
didsemver export --output billing-audit.zip
```

---

## Next Steps

- Have an existing codebase? Continue to [02. Brownfield Adoption](02-brownfield-adoption.md).
- Automate these gates in CI? Read [CI/CD Quality Gates](../02-guides/ci-cd-gates.md).
- Customize release prose? Read [Deterministic NLG Narrator & Lexicon](../02-guides/narrator-and-lexicon.md).
