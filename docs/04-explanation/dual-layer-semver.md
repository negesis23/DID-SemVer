---
title: Dual-Layer DID-SemVer
description: Deep dive into Layer-1 SemVer 2.0.0 short tags, 6-character governance digests, Layer-2 cryptographic vectors, citations, Merkle proofs, and deterministic narration.
status: stable
owner: "@didsemver/core-engineers"
last_reviewed: 2026-12-11
tags: [explanation, semver, cryptography]
hide:
  - footer
---

# Dual-Layer DID-SemVer

Traditional Semantic Versioning (`MAJOR.MINOR.PATCH`) communicates *intent* about API compatibility, but it carries no cryptographic proof that the underlying specifications, architectural invariants, or tests actually passed. **Dual-Layer DID-SemVer** (`src/didsemver/domain/models/did_sem_ver.py`) solves this by pairing a registry-compatible **Layer-1 short tag** with a self-verifying **Layer-2 full cryptographic vector**.

```mermaid
flowchart LR
    V["DidSemVer Model"] --> L1["Layer 1: short_format()<br/>0.1.0-alpha.a1b2c3 / 1.0.0+a1b2c3"]
    V --> L2["Layer 2: format()<br/>0x02-ALP.1-1.1.0.1.0+feat@[K1:...|GIT:...]~9f8e7d6c"]
    L2 -- "SHA-256[:6]" --> D["gov_digest: a1b2c3"]
    D --> L1
    V -- "explain()" --> N["Deterministic NLG Narrator"]
```

## Layer 1: Short SemVer (`short_format()`)

Layer 1 is designed for Git tags, `pyproject.toml` / `package.json` manifests, OCI image tags, and package registries that require strict SemVer 2.0.0 syntax.

Implemented in `DidSemVerShortFormatMixin.short_format()`:

- **Pre-production stages (`0x00-DRF` through `0x04-RCD`)**: formatted as `<major>.<minor>.<patch>-<stage_slug>.<gov_digest>`.
- **Production Immutable (`0x05-PRD`)**: formatted as `<major>.<minor>.<patch>+<gov_digest>` (using SemVer build metadata because `PRD` is a finalized release rather than a pre-release).

| Stage Code | Stage Slug (`smap`) | Example Layer-1 Tag |
| :--- | :--- | :--- |
| `0x00-DRF` | `draft` | `0.1.0-draft.3f8a1c` |
| `0x01-PRT` | `proto` | `0.1.0-proto.9c2e04` |
| `0x02-ALP` | `alpha` | `0.1.0-alpha.a1b2c3` |
| `0x03-BET` | `beta` | `0.1.0-beta.7d4e12` |
| `0x04-RCD` | `rc` | `0.1.0-rc.5b90fa` |
| `0x05-PRD` | *(none)* | `1.0.0+e41c88` |

## Layer 2: Full Cryptographic Vector (`format()`)

Layer 2 (`DidSemVerFormatMixin.format()`) is the canonical, machine-parseable governance vector stored in `.agent-gov/MANIFEST.lock`, `.agent-gov/LEDGER.jsonl`, and `.agent-gov/VERSION_LEDGER.md`.

### Grammar & Anatomy

```text
<stage>.<epoch>-<k1>.<k2>.<k3_major>.<k3_minor>.<k3_patch>+<label>[!]@[K1:<list>|K2:<list>|K3:<list>|TSK:<list>|ISS:<list>|GIT:<list>]~<ast_proof>
```

Example:

```text
0x02-ALP.1-1.1.0.1.0+feat@[K1:K1-01|K2:INV-SEC-01|K3:AUTH-01.1|TSK:feat/auth|ISS:AUTH-42|GIT:a91c3f2]~4e8b12a0
```

Each segment is strictly typed and validated by `DidSemVerParseMixin.parse()` using a compiled regular expression:

1. **`<stage>`** (`0x0[0-5]-[A-Z]{3}`): Active governance stage (`0x00-DRF` to `0x05-PRD`).
2. **`<epoch>`** (`int`): Governance epoch counter (defaults to `1`).
3. **`<k1>.<k2>`** (`int.int`): Meta-Kernel (`K1`) and Architectural Invariants (`K2`) major revision counters.
4. **`<k3_major>.<k3_minor>.<k3_patch>`** (`int.int.int`): Domain feature SemVer triplet driven by Conventional Commits (`MAJOR` on breaking changes, `MINOR` on `feat`, `PATCH` on `fix`/maintenance).
5. **`+<label>[!]`** (`[a-z]+(!)?`): Semantic change label (`feat`, `fix`, `sec`, `breaking`, etc.) with an optional `!` suffix when `breaking=True`.
6. **`@[...]`**: Six pipe-delimited provenance citation buckets.
7. **`~<ast_proof>`** (`[0-9a-fA-F]{8}`): 8-character lowercase hex Merkle proof prefix.

## The `gov_digest` Binding

The 6-character `gov_digest` is **not** a random identifier—it is a deterministic cryptographic commitment over the entire Layer-2 vector (`DidSemVerGovDigestMixin.gov_digest()`):

```python
def gov_digest(self) -> str:
    return hashlib.sha256(self.format().encode("utf-8")).hexdigest()[:6]
```

Because `gov_digest()` hashes `self.format()`, changing *any* field—stage, SemVer triplet, breaking flag, citation ID, or `ast_proof`—immediately invalidates the Layer-1 digest. This binds the human-readable Git tag directly to the full governance state.

## Provenance Citation Buckets (`K1`, `K2`, `K3`, `TSK`, `ISS`, `GIT`)

During `compile_and_bump()`, the compiler populates six citation lists (empty lists serialize as `NONE` in Layer 2):

| Bucket | Source | Cap | Purpose |
| :--- | :--- | :--- | :--- |
| `K1` | `Category.K1_KERNEL` rules | Top 3 | Meta-Kernel governance rules active during compilation |
| `K2` | `Category.K2_INVARIANT` rules | Top 3 | Architectural invariants enforced at `0x02-ALP+` |
| `K3` | `Category.K3_DOMAIN` rules | Top 4 | Domain feature specifications bound to code and tests |
| `TSK` | `rule.spec.branch` | Top 3 (sorted) | Task branches associated with governed specs |
| `ISS` | `rule.spec.issue` | Top 3 (sorted) | Issue/ticket identifiers (e.g., `JIRA-101`, `#42`) |
| `GIT` | `_git_head_short(project_root)` | 1 (omitted if `UNCOMMITTED`) | Short Git commit SHA at compilation time |

## `ast_proof` & Merkle Binding

`ast_proof` is the 8-character lowercase hex prefix of `GovernanceSnapshot.merkle_root` (`snap.merkle_root[:8]`). The underlying `merkle_root` is computed over both governed specification hashes and source file hashes, ensuring that a version vector cannot be replayed against modified source code or altered `.agent-gov/` specs without changing both `~<ast_proof>` and `<gov_digest>`.

## `DidSemVer.explain()` & Version Resolution

### `DidSemVer.explain()`

`DidSemVerExplainMixin.explain()` delegates to the deterministic NLG engine (`narrate_version()`), translating the terse Layer-2 vector into human-readable prose without LLM calls:

```python
ver.explain(snap=snap, project_root=root, lang="en", mode="narrative")
```

### Resolving Layer-1 to Layer-2 (`didsemver resolve`)

`resolve_version(project_root, query)` strips an optional leading `v` and searches three sources in strict precedence order:

1. **`.agent-gov/MANIFEST.lock`**: Checks `short_version`, `gov_digest`, and `version`. If matched, returns the sealed manifest metadata plus `concise` and `narrative` explanations.
2. **`.agent-gov/VERSION_LEDGER.md`**: Scans historical release blocks in reverse chronological order (`reversed(...)`) for matching `**Vector**:` entries.
3. **Live Scan Fallback**: Runs `scan_governance(project_root)` and compares against the current workspace's `short_format()`, `gov_digest()`, and `format()`.
