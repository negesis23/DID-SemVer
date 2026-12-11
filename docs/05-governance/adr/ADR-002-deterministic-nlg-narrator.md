---
title: "ADR-002: Deterministic NLG Narrator"
description: Architecture decision record for replacing LLM-based or static string version summaries with a 3-layer deterministic NLG engine.
status: stable
owner: "@didsemver/core-engineers"
last_reviewed: 2026-12-11
tags: [governance, adr, nlg]
hide:
  - footer
---

# ADR-002: Deterministic NLG Narrator

- **Status**: Accepted
- **Date**: 2026-12-11

## Context

Layer-2 DID-SemVer vectors (e.g., `0x02-ALP.1-1.1.0.1.0+feat@[K1:K1-01|K2:INV-SEC-01|K3:AUTH-01.1|TSK:feat/auth|ISS:AUTH-42|GIT:a91c3f2]~4e8b12a0`) are machine-verifiable but difficult for humans to scan in `MANIFEST.lock`, `VERSION_LEDGER.md`, and `didsemver resolve` output. Using an external LLM to summarize versions would introduce network latency, non-determinism, API key dependencies, and CI flakiness; conversely, a single hardcoded `f-string` produces robotic boilerplate and cannot adapt to locales or project terminology.

## Decision

Implement a **3-layer deterministic NLG engine** inside `src/didsemver/domain/narrator/`:

1. **Lexicon Registry (`load_lexicon.py` + `resources/lexicon.yaml`)**: Bundles `en` and `id` phrasebanks, deep-merged with `.agent-gov/lexicon.yaml` and `GovConfig.narrator.custom_lexicon`. Variant selection hashes `f"{ver.format()}:{ver.ast_proof}"` via SHA-256 so phrasing is varied yet 100% reproducible.
2. **Snapshot Context Enricher (`narrate_version.py`)**: Resolves `K3` and `K2` rule IDs against `GovernanceSnapshot.rules` to surface rule titles, feature scopes, provenance (`ISS`, `TSK`, `GIT`), and `0x03-BET` `ExecEvidence` counts.
3. **Oxford-Comma Joiner & Mode Synthesizer (`join_natural.py`)**: Formats bounded inline lists (`max_inline_items`) with localized overflow counts and renders `concise` (single-sentence) or `narrative` (multi-sentence) output via `DidSemVer.explain()`.

## Consequences

- **Zero external dependencies**: Summaries render offline in `<1ms` during `compile_and_bump()` and `resolve_version()`.
- **Cryptographic reproducibility**: Identical inputs always yield byte-identical `human_summary` strings inside signed `MANIFEST.lock` files.
- **Extensibility**: Teams can customize phrasing or add languages via `.agent-gov/lexicon.yaml` without modifying `didsemver` source code.
