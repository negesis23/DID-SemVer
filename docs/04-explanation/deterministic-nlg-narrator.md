---
title: Deterministic NLG Narrator
description: Architecture of the 3-layer deterministic Natural Language Generation (NLG) engine powering DidSemVer.explain() and human summaries.
status: stable
owner: "@didsemver/core-engineers"
last_reviewed: 2026-12-11
tags: [explanation, nlg, narrator]
hide:
  - footer
---

# Deterministic NLG Narrator

`didsemver` translates dense Layer-2 cryptographic vectors (`0x02-ALP.1-1.1.0.1.0+feat@[...]~4e8b12a0`) into fluent, human-readable release summaries via `narrate_version()` (`src/didsemver/domain/narrator/narrate_version.py`) and `DidSemVer.explain()`.

Unlike LLM-based summarizers, the narrator is **100% deterministic, offline, and zero-latency**: given the same `DidSemVer` vector, `GovernanceSnapshot`, and `GovConfig`, it always produces the exact same prose.

```mermaid
flowchart LR
    L1["Layer 1: Lexicon Registry<br/>lexicon.yaml + deep_merge overrides<br/>SHA-256 variant picker"] --> L2["Layer 2: Snapshot Context Enricher<br/>K3 titles, feature scopes, K2 invariants<br/>TSK/ISS/GIT provenance, ExecEvidence"]
    L2 --> L3["Layer 3: Oxford-Comma Joiner & Synthesizer<br/>join_natural() + concise/narrative templates"]
```

## Layer 1: Lexicon Registry & Deterministic Variant Picker

The lexicon is stored in `src/didsemver/resources/lexicon.yaml` and loaded by `load_lexicon()` (`src/didsemver/domain/narrator/load_lexicon.py`):

1. **Built-in Multi-Language Baseline**: Ships with complete `en` (English) and `id` (Indonesian) lexicons containing:
   - `stages`: Phrasing variants per stage (`0x00-DRF` through `0x05-PRD`).
   - `semantic_verbs`: Action phrases keyed by Conventional Commit label (`feat`, `fix`, `sec`, `perf`, `refactor`, `test`, `docs`, `build`, `ci`, `chore`, `revert`, `style`, `release`, `breaking`, `default`).
   - `connectors`: Localized conjunctions (`and` / `dan`) and overflow pluralization templates (`additional_singular`, `additional_plural`, `additional_invariant_singular`, `additional_invariant_plural`).
   - `phrases`: Sentence templates (`concise_template`, `narrative_template`) and clause fragments (`across_features`, `delivering_specs`, `enforcing_invariants`, `ticket_clause`, `branch_clause`, `commit_clause`, `kernel_clause`, `evidence_clause`, `merkle_clause`).
2. **Three-Tier Override Merging (`_deep_merge`)**:
   - Base built-in `lexicon.yaml`
   - Project-level override file (`.agent-gov/lexicon.yaml`, configurable via `cfg.narrator.lexicon_override_path`)
   - Inline dictionary override (`cfg.narrator.custom_lexicon` in `config.yaml`)
3. **Deterministic Variant Selection (`_pick_variant`)**:
   - To avoid repetitive boilerplate without introducing randomness, `_pick_variant()` hashes a deterministic seed derived from `f"{ver.format()}:{ver.ast_proof}"` using SHA-256:

```python
idx = int(hashlib.sha256(seed.encode("utf-8")).hexdigest()[:8], 16) % len(options)
```

   - The same version vector and Merkle proof always select the exact same stage intro and semantic verb.

## Layer 2: Snapshot Context Enricher

When a `GovernanceSnapshot` is supplied to `narrate_version(ver, snap=snap, ...)`, Layer 2 enriches raw citation IDs into domain-meaningful labels:

- **`K3` Specification Labels & Feature Scopes**: Iterates `ver.k3_citations` (skipping `"NONE"`), looks up each `RuleNode` in `snap.rules`, collects unique `node.feature` scopes, and formats each spec as `"{title} ({rid})"` when `cfg.narrator.include_rule_ids` is `True` (or `"{title}"` when `False`). If no features are found on cited rules, falls back to `snap.features`.
- **`K2` Architectural Invariants**: Resolves `ver.k2_citations` against `snap.rules` to surface human-readable invariant titles alongside their IDs.
- **Provenance & Execution Evidence**: Reads `ver.iss_citations` (tickets), `ver.tsk_citations` (branches), `ver.git_citations` (commit SHA), and `len(snap.evidence)` (verified `0x03-BET` execution checks).

## Layer 3: Oxford-Comma Joiner & Mode Synthesizer

### `join_natural()`

`src/didsemver/domain/narrator/join_natural.py` formats variable-length lists into grammatical prose with overflow capping (`max_inline`, controlled by `cfg.narrator.max_inline_items`, default `2`):

| Input Count (with `max_inline=2`) | Output Format |
| :--- | :--- |
| `1` item (`["A"]`) | `"A"` |
| `2` items (`["A", "B"]`) | `"A and B"` |
| `3` items (`["A", "B", "C"]`) | `"A, B, and 1 additional specification"` |
| `4` items (`["A", "B", "C", "D"]`) | `"A, B, and 2 additional specifications"` |

Note that feature scopes use `max_inline=3` with `"1 other module"` / `"{count} other modules"`, while `K3` specs and `K2` invariants use `cfg.narrator.max_inline_items` and localized `connectors`.

### Output Modes (`concise` vs. `narrative`)

- **`concise` mode** (stored as `human_summary` in `MANIFEST.lock` and `VERSION_LEDGER.md`):
  Produces a single dense sentence combining stage intro, Layer-1 `short_version`, semantic verb, feature scope, cited specs, compatibility/breaking suffix, and `ast_proof`.
- **`narrative` mode** (default for `narrator.default_mode` and `didsemver resolve`):
  Produces a two-part release narrative:
  1. The core summary sentence.
  2. A provenance & governance sentence weaving `ISS` tickets, `TSK` branches, `GIT` commits, `K1`/`K2` kernel versions, enforced `K2` invariants, `ExecEvidence` count, and the `ast_proof` Merkle seal.
