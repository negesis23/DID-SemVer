# Maintainers

This document outlines the responsibilities, release checklist, and cryptographic key-management practices for DID-SemVer maintainers.

## Active Maintainers

| Handle / Team | Role | Scope |
| :--- | :--- | :--- |
| **DID-SemVer Maintainers** (`@didsemver/maintainers`) | Lead Maintainers | Architecture, Security, Release Signing, MCP & CLI |

*(See `pyproject.toml` for package authorship and `CODE_OF_CONDUCT.md` for community enforcement contacts.)*

---

## Maintainer Responsibilities

- **Architectural Stewardship**: Enforce Clean/Hexagonal boundaries (`domain/`, `application/`, `adapters/`, `entrypoints/`, `resources/`, `ui/`), the zero module-level docstrings policy, zero hardcoded templates policy (`.j2` only), and zero magic numbers policy (`GovConfig`).
- **PR & RFC/ADR Review**: Review pull requests, triage issues, guide RFCs to ADRs, and ensure all tests, `ruff`, and `mypy` checks pass before merge.
- **Security & Trust**: Respond to private GitHub Security Advisories within 48 hours per [SECURITY.md](SECURITY.md) and maintain `SecurityConfig` default patterns.
- **Release Management**: Manage stage promotions (`0x00-DRF` → `0x05-PRD`), `CHANGELOG.md` updates, Ed25519 manifest signing, and package publishing.

---

## Release Checklist

Before cutting a new release (e.g., `0.1.0` → `0.1.1` or `0.2.0`):

1. **Verify Clean Workspace & Version Sync**:
   - Confirm `src/didsemver/__init__.py` (`__version__`) matches the target release version.
   - Confirm `git status` is clean on the release branch.
2. **Run Full Quality & Security Checks**:
   ```bash
   PYTHONPATH=src python3 -m unittest discover -s tests -q
   ruff check src tests
   mypy src
   ```
3. **Run Governance Gatekeeper & Diagnostics**:
   ```bash
   didsemver doctor
   didsemver validate --stage 0x04-RCD
   didsemver swarm
   ```
4. **Update `CHANGELOG.md` & Generated Docs**:
   - Move items from `[Unreleased]` (if any) into the new version section following [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/).
   - Regenerate docs if applicable (`didsemver docs`, `didsemver index`).
5. **Promote to `0x05-PRD` & Verify Integrity**:
   ```bash
   didsemver promote --stage 0x05-PRD
   didsemver verify
   ```
6. **Tag & Build Distribution**:
   ```bash
   didsemver git release
   python3 -m build
   ```

---

## Ed25519 Key Management

- **Local Signing Keys**: Stored in `.agent-gov/.keys/` (gitignored; **never** commit private keys).
- **Trusted Public Keys**: Stored in `.agent-gov/trust/<key_id>.pub` and committed to the repository so any contributor or CI runner can run `didsemver verify` against `MANIFEST.lock`.
- **Key Rotation**:
  1. Generate a new keypair via `didsemver keys init` (or rotate keys).
  2. Keep the previous `.pub` key in `.agent-gov/trust/` if historical `LEDGER.jsonl` or `SUBAGENT_RECEIPTS/` verification requires it, or re-sign `MANIFEST.lock` with the new active key via `didsemver compile`.
  3. Record the rotation event in `LEDGER.jsonl` and an ADR if trust roots change across maintainers.
- **Compromise Response**: If a maintainer signing key is suspected compromised, immediately revoke the compromised `.pub` file from `.agent-gov/trust/`, generate a fresh keypair, re-compile and sign `MANIFEST.lock`, and publish a security advisory per [SECURITY.md](SECURITY.md).
