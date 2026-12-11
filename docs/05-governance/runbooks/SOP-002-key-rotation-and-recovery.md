---
title: "SOP-002: Ed25519 Key Rotation & Recovery"
description: Standard operating procedure for rotating Ed25519 signing keys, recovering from lost private keys or MANIFEST_TAMPERED errors, and re-sealing governance state.
status: stable
owner: "@didsemver/maintainers"
last_reviewed: 2026-12-11
tags: [governance, runbook, sop, security]
hide:
  - footer
---

# SOP-002: Ed25519 Key Rotation & Recovery

## Overview

`didsemver` signs `.agent-gov/MANIFEST.lock`, `.agent-gov/LEDGER.jsonl` entries, and `.agent-gov/SUBAGENT_RECEIPTS/*.json` using Ed25519 keypairs:

- **Private keys** (`<key_id>.pem`, `0o600`): Stored outside the repository by default in `~/.local/share/didsemver/keys/` (overridable via `DIDSEMVER_KEY_DIR`).
- **Public keys** (`<key_id>.pub`): Committed inside `.agent-gov/trust/` so CI runners and teammates can verify signatures offline.
- **Key ID (`key_id`)**: First 16 hex characters of `SHA-256(raw_ed25519_public_key)`.

## Triggers

1. **Scheduled or Personnel Key Rotation**: A maintainer leaves or periodic cryptographic rotation is required.
2. **Lost Private Key**: `sign_text` cannot find a matching `<key_id>.pem` in `key_dir()` for any key in `.agent-gov/trust/`.
3. **`MANIFEST_TAMPERED` Violation**: `0x00-DRF` reports that `.agent-gov/MANIFEST.lock` fails Ed25519 verification against `.agent-gov/trust/`.

## Procedure A: Planned Key Rotation (Zero Downtime)

1. **Verify current state is clean**:
   ```bash
   didsemver doctor --json
   didsemver validate --stage 0x00-DRF
   ```
2. **Retire the old private key** (move, do not delete yet if older receipts still need audit reference, or remove from `key_dir()` so `ensure_keys()` generates a fresh keypair):
   ```bash
   mv ~/.local/share/didsemver/keys/<old_key_id>.pem ~/.local/share/didsemver/keys/<old_key_id>.pem.bak
   ```
3. **Generate and register the new keypair** by running a governance bump or explicit key generation; `ensure_keys()` will create a new `<new_key_id>.pem` (`0o600`) in `key_dir()` and write `<new_key_id>.pub` into `.agent-gov/trust/`:
   ```bash
   didsemver compile --bump PATCH
   ```
4. **Keep `<old_key_id>.pub` in `.agent-gov/trust/`** so historical `SUBAGENT_RECEIPTS` and `LEDGER.jsonl` entries remain verifiable, and commit the new `.agent-gov/trust/<new_key_id>.pub` and `.agent-gov/MANIFEST.lock`.
5. **Revoke a compromised key** (only if the private key was leaked): remove `<compromised_key_id>.pub` from `.agent-gov/trust/`, re-seal `MANIFEST.lock` with `didsemver compile`, and re-run `didsemver swarm` if `0x04-RCD` subagent receipts were signed with the compromised key.

## Procedure B: Recovering from `MANIFEST_TAMPERED` or Lost Private Key

1. **Diagnose the mismatch**:
   ```bash
   didsemver doctor --json
   git diff .agent-gov/MANIFEST.lock .agent-gov/trust/
   ```
2. **Check if `DIDSEMVER_KEY_DIR` is misconfigured**:
   - In CI or containers, ensure `DIDSEMVER_KEY_DIR` points to the mounted signing key directory and that `.agent-gov/trust/<key_id>.pub` is committed.
3. **If `MANIFEST.lock` was edited manually**:
   - Revert manual edits (`git checkout -- .agent-gov/MANIFEST.lock`) and re-run `didsemver validate`.
4. **If the private key is permanently lost**:
   - Ensure `.agent-gov/trust/` retains the old `.pub` file for historical verification if needed, or generate a new keypair via `didsemver compile` after verifying all `K1`/`K2`/`K3` rules pass (`didsemver validate --stage 0x02-ALP`).
5. **Verify chain integrity after recovery**:
   ```bash
   didsemver validate --stage 0x00-DRF
   ```
   Confirm zero `MANIFEST_TAMPERED` and zero `LEDGER_BROKEN` violations.
