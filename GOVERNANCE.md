# Project Governance

DID-SemVer practices **dogfooded governance**: the project governs its own evolution using the same `.agent-gov/` specification topology, invariant gates, and Dual-Layer SemVer lifecycle that it provides to users.

---

## Governance Roles

1. **Users & Contributors**: Anyone who uses DID-SemVer, reports issues, proposes RFCs, or submits pull requests in accordance with [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
2. **Maintainers**: Core stewards listed in [MAINTAINERS.md](MAINTAINERS.md) with commit access, Ed25519 release-signing authority, and responsibility for reviewing RFCs/ADRs, enforcing architectural invariants, and cutting releases.
3. **Autonomous Subagent Roles**: When AI coding agents operate within the repository, they are scoped to explicit swarm roles (`feature-implementer`, `security-auditor`, `verifier`) enforced by `didsemver hook` and `didsemver swarm`.

---

## Decision-Making via RFCs & ADRs

Significant changes to DID-SemVer's architecture, stage gates, cryptographic formats, or public interfaces must follow a documented proposal and decision workflow:

### 1. Request for Comments (`RFC-NNN`)
- **When required**: New lifecycle stages, breaking changes to `DidSemVer` Layer-1/Layer-2 syntax, new MCP tools, changes to `GovConfig` schemas, or new AI CLI plugin integrations.
- **How to create**:
  ```bash
  didsemver add-rfc --title "Proposal Title" --summary "..." --proposal "..."
  ```
  Or via the `didsemver_add_rfc` MCP tool. RFCs are stored under `.agent-gov/02_ARCH_INVARIANTS/RFC/`.
- **Review**: Open for maintainer and community discussion. Consensus requires approval from at least one Maintainer and zero unresolved architectural invariant conflicts.

### 2. Architecture Decision Records (`ADR-NNN`)
- **When required**: Once an RFC or design choice is accepted, the binding decision, context, and consequences are captured in a version-bound ADR.
- **How to create**:
  ```bash
  didsemver add-adr --title "Decision Title" --context "..." --decision "..." --consequences "..."
  ```
  Or via `didsemver_add_adr`. ADRs are stored under `.agent-gov/02_ARCH_INVARIANTS/ADR/`.

### 3. Learned Invariants (`K2`)
- Recurring operational or agent mistakes are promoted to permanent `K2` invariant rules via `didsemver learn` (or `didsemver_learn_invariant`), recorded in `.agent-gov/02_ARCH_INVARIANTS/LEARNED_INVARIANTS.md` and indexed in `.agent-gov/LEAN_INDEX.md`.

---

## Release Approval Gates (`0x04-RCD` → `0x05-PRD`)

DID-SemVer releases progress monotonically through `Stage.order` (`0x00-DRF` → `0x01-PRT` → `0x02-ALP` → `0x03-BET` → `0x04-RCD` → `0x05-PRD`). Promotion from Release Candidate (`0x04-RCD`) to Production (`0x05-PRD`) requires all automated and human/consensus gates to pass:

| Gate | Requirement | Verification Mechanism |
| :--- | :--- | :--- |
| **1. Task & Spec Completion** | All `FEAT_*/TASKS.md` and `SPECS.md` checkboxes marked `[x]` | `didsemver validate --stage 0x04-RCD` |
| **2. Test & AST Evidence** | Full unit suite (`PYTHONPATH=src python3 -m unittest discover -s tests -q`), `ruff`, `mypy`, zero stubs, zero tautological assertions | `check_bet` / `check_rcd` |
| **3. 3-Role Consensus Swarm** | `feature-implementer`, `security-auditor`, and `verifier` receipts signed and stored in `.agent-gov/SUBAGENT_RECEIPTS/` | `didsemver swarm` / `didsemver_promote_pipeline` |
| **4. Cryptographic Integrity** | Valid Ed25519 signature on `MANIFEST.lock` and unbroken SHA-256 chain in `LEDGER.jsonl` | `didsemver verify` |
| **5. Clean Git & Release Sign-Off** | Clean working tree, Conventional Commits `CHANGELOG.md` updated, Maintainer approval, and signed Git tag | `didsemver promote --stage 0x05-PRD` & `didsemver git release` |

If a defect or regression is discovered after `0x04-RCD` or `0x05-PRD`, a Maintainer must explicitly demote the stage with an audit reason:
```bash
didsemver demote --stage 0x03-BET --reason "Regression found in ..."
```
