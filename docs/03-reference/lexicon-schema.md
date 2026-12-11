---
title: Lexicon Schema Reference
description: Complete schema reference for lexicon.yaml, template placeholders, deterministic variant selection, and .agent-gov/lexicon.yaml deep-merge overrides.
status: stable
owner: "@didsemver/core-engineers"
last_reviewed: 2026-12-10
tags: [reference, lexicon, narrator, i18n]
hide:
  - footer
---

# Lexicon Schema Reference (`lexicon.yaml`)

The DID-SemVer Version Narrator (`didsemver.domain.narrator.narrate_version`) translates machine-verifiable Dual-Layer DID-SemVer vectors into deterministic, human-readable release prose for `MANIFEST.lock`, `VERSION_LEDGER.md`, `CHANGELOG.md`, `RELEASE_NOTES.md`, `didsemver_scan`, `didsemver_compile_bump`, `didsemver_resolve`, and `didsemver_narrate`.

The built-in resource is `src/didsemver/resources/lexicon.yaml`, and projects can customize or extend it via `.agent-gov/lexicon.yaml` and `narrator.custom_lexicon` in `.agent-gov/config.yaml`.

---

## Top-Level Structure

| Key | Type | Description |
| :--- | :--- | :--- |
| `version` | `int` | Lexicon schema version (currently `1`). |
| `en` | `LanguageLexicon` | English lexicon block (default fallback language). |
| `id` | `LanguageLexicon` | Indonesian lexicon block. |
| `<custom_lang>` | `LanguageLexicon` | Any additional ISO language key (e.g., `ja`, `de`, `fr`) added via overrides. If a requested `lang` is not found, the narrator falls back to `en`. |

Each language block contains four required sections: `stages`, `semantic_verbs`, `connectors`, and `phrases`.

---

## Language Block Sections

### 1. `stages`

Maps each canonical 6-stage governance code to a string or list of variant strings used as `{stage_intro}`.

| Stage Key | Built-in `en` Variants | Built-in `id` Variants |
| :--- | :--- | :--- |
| `0x00-DRF` | `"Initial architectural draft"`, `"Early specification baseline"`, `"Exploratory design draft"`, `"Foundational governance draft"` | `"Draf arsitektur awal"`, `"Baseline spesifikasi awal"`, `"Draf rancangan awal"` |
| `0x01-PRT` | `"Functional prototype"`, `"Code-bound prototype"`, `"Initial working implementation"`, `"Early executable prototype"` | `"Prototipe fungsional"`, `"Implementasi awal terikat kode"`, `"Prototipe kerja awal"` |
| `0x02-ALP` | `"Security-audited alpha build"`, `"Invariant-verified alpha milestone"`, `"Hardened alpha release"`, `"AST-audited alpha candidate"` | `"Rilis alpha teraudit keamanan"`, `"Milestone alpha terverifikasi invariant"`, `"Rilis alpha teruji AST"` |
| `0x03-BET` | `"Test-verified beta candidate"`, `"Automated-suite verified beta release"`, `"Integration-hardened beta build"`, `"Gate-validated beta milestone"` | `"Kandidat beta terverifikasi pengujian"`, `"Rilis beta tervalidasi suite otomatis"`, `"Build beta teruji integrasi"` |
| `0x04-RCD` | `"Consensus-approved release candidate"`, `"Multi-agent verified release candidate"`, `"Production-ready release candidate"`, `"Pre-release governance candidate"` | `"Kandidat rilis disetujui konsensus"`, `"Kandidat rilis terverifikasi multi-agen"`, `"Kandidat rilis siap produksi"` |
| `0x05-PRD` | `"Production-immutable release"`, `"Cryptographically sealed production release"`, `"Production-locked governance release"`, `"Enterprise production release"` | `"Rilis produksi final yang terkunci"`, `"Rilis produksi tersegel kriptografi"`, `"Rilis produksi enterprise"` |

### 2. `semantic_verbs`

Maps each Conventional Commit / DID-SemVer semantic label (or `"breaking"` / `"default"`) to a string or list of variant strings used as `{semantic_verb}`. When `ver.breaking` is `true`, the `"breaking"` key takes precedence over `ver.semantic_label`. If a label is absent, `"default"` is used.

Supported keys:

- `feat`
- `fix`
- `sec`
- `perf`
- `refactor`
- `test`
- `docs`
- `build`
- `ci`
- `chore`
- `revert`
- `style`
- `release`
- `breaking`
- `default`

### 3. `connectors`

Controls natural-language list joining (`join_natural`) when formatting features, K3 specifications, K2 invariants, tickets, and branches.

| Key | Built-in `en` | Built-in `id` | Placeholders | Description |
| :--- | :--- | :--- | :--- | :--- |
| `and` | `"and"` | `"dan"` | — | Conjunction placed before the final list item. |
| `additional_singular` | `"1 additional specification"` | `"1 spesifikasi tambahan"` | — | Suffix when exactly 1 K3 specification exceeds `narrator.max_inline_items`. |
| `additional_plural` | `"{count} additional specifications"` | `"{count} spesifikasi tambahan"` | `{count}` | Suffix when 2+ K3 specifications exceed `narrator.max_inline_items`. |
| `additional_invariant_singular` | `"1 additional invariant"` | `"1 invariant tambahan"` | — | Suffix when exactly 1 K2 invariant exceeds `narrator.max_inline_items`. |
| `additional_invariant_plural` | `"{count} additional invariants"` | `"{count} invariant tambahan"` | `{count}` | Suffix when 2+ K2 invariants exceed `narrator.max_inline_items`. |

### 4. `phrases`

Clause templates and top-level `concise_template` / `narrative_template` strings.

| Key | Built-in `en` | Placeholders | When Emitted |
| :--- | :--- | :--- | :--- |
| `breaking_clause` | `"with breaking API/contract changes superseding prior compatibility"` | — | When `ver.breaking` is `true`. |
| `compat_clause` | `"while maintaining backward compatibility"` | — | When `ver.breaking` is `false` and `ver.semantic_label == "feat"`. |
| `across_features` | `"across {features}"` | `{features}` | When one or more `FEAT_*` modules are resolved from `k3_citations` or snapshot features. |
| `delivering_specs` | `"delivering {specs}"` | `{specs}` | When `k3_citations` contains non-`NONE` rule IDs. |
| `enforcing_invariants` | `"while enforcing {invariants}"` | `{invariants}` | In `narrative` mode when `k2_citations` contains non-`NONE` rule IDs. |
| `no_explicit_invariants` | `"without explicit K1/K2 overrides"` | — | Reserved lexicon key for invariant-free phrasing. |
| `provenance_prefix` | `"Developed"` | — | Prefix before ticket/branch/commit clauses in `narrative` mode. |
| `ticket_clause` | `"under ticket {tickets}"` | `{tickets}` | In `narrative` mode when `iss_citations` is non-empty. |
| `branch_clause` | `"on branch {branches}"` | `{branches}` | In `narrative` mode when `tsk_citations` is non-empty. |
| `commit_clause` | `"(commit {commits})"` | `{commits}` | In `narrative` mode when `git_citations` is non-empty. |
| `kernel_clause` | `"operating under Meta-Kernel v{k1} and Architectural Invariants v{k2}"` | `{k1}`, `{k2}` | Always in `narrative` mode. |
| `evidence_clause` | `"backed by {count} verified execution check(s)"` | `{count}` | In `narrative` mode when `snap.evidence` is non-empty. |
| `merkle_clause` | `"and cryptographically sealed via AST/Spec Merkle proof {proof}"` | `{proof}` | Always at the end of `governance_sentence` in `narrative` mode. |
| `concise_template` | `"{stage_intro} v{short_version} {semantic_verb}{scope_clause}{spec_clause}{breaking_suffix}, sealed via Merkle proof {proof}."` | See below | Used when `mode="concise"` (e.g., `human_summary`). |
| `narrative_template` | `"{stage_intro} v{short_version} {semantic_verb}{scope_clause}{spec_clause}{breaking_suffix}. {provenance_sentence}{governance_sentence}"` | See below | Used when `mode="narrative"` (e.g., `human_narrative`). |

---

## Template Placeholders

### `concise_template` Placeholders

| Placeholder | Source | Example |
| :--- | :--- | :--- |
| `{stage_intro}` | Selected variant from `stages[ver.stage.code]` | `"Test-verified beta candidate"` |
| `{short_version}` | `ver.short_format()` | `"1.2.0-bet.3+9a1b2c"` |
| `{semantic_verb}` | Selected variant from `semantic_verbs[key]` | `"delivers new functional capabilities"` |
| `{scope_clause}` | `""` or `" " + phrases.across_features` | `" across FEAT_AUTH and FEAT_BILLING"` |
| `{spec_clause}` | `""` or `" — " + phrases.delivering_specs` | `" — delivering Token Rotation (AUTH-01.1)"` |
| `{breaking_suffix}` | `""`, `" " + breaking_clause`, or `" " + compat_clause` | `" while maintaining backward compatibility"` |
| `{proof}` | `ver.ast_proof` (Merkle proof segment) | `"9a1b2c3d"` |

### `narrative_template` Placeholders

Includes all `concise_template` placeholders (except `{proof}`, which is embedded inside `{governance_sentence}`) plus:

| Placeholder | Description |
| :--- | :--- |
| `{provenance_sentence}` | Empty string if no `iss_citations`, `tsk_citations`, or `git_citations`; otherwise `"{provenance_prefix} {ticket_clause} {branch_clause} {commit_clause}, "`. |
| `{governance_sentence}` | Combines `kernel_clause`, optional `enforcing_invariants`, optional `evidence_clause`, and `merkle_clause` prefixed with `"This build "` / `"this build "` (English) or `"Build ini "` / `"build ini "` (non-English). |

---

## Deterministic Variant Selection

Whenever a `stages` or `semantic_verbs` entry is a YAML list, `narrate_version` selects an element deterministically (never randomly) using the first 8 hex characters of the SHA-256 hash of a seed string:

- Stage variant seed: `"{ver.format()}:{ver.ast_proof}:stage"`
- Semantic verb seed: `"{ver.format()}:{ver.ast_proof}:verb"`

This guarantees identical prose across repeated runs, CI machines, and MCP calls for the same vector and AST proof, while varying phrasing naturally across different releases. Passing a single string instead of a list pins that exact phrase.

---

## Deep-Merge Precedence (`.agent-gov/lexicon.yaml` & `custom_lexicon`)

`load_lexicon` resolves the active lexicon in three layers using recursive dictionary deep-merge (`_deep_merge`):

1. **Built-in base**: `didsemver/resources/lexicon.yaml`
2. **Project file override**: `.agent-gov/lexicon.yaml` (or the path configured in `narrator.lexicon_override_path` in `.agent-gov/config.yaml`)
3. **Inline config override**: `narrator.custom_lexicon` inside `.agent-gov/config.yaml`

### Merge Semantics

- **Dictionaries (`dict`)** are merged recursively by key: overriding `en.phrases.provenance_prefix` preserves all other `en.phrases`, `en.stages`, and `id` entries.
- **Lists (`list`) and scalars (`str`, `int`)** replace the corresponding key wholesale: setting `en.stages.0x03-BET` to a 1-item list replaces the 4 built-in variants for `0x03-BET` without affecting `0x02-ALP` or `0x04-RCD`.
- **Invalid/unreadable override files** are safely ignored so governance compilation never crashes on a malformed optional lexicon file.

### Example `.agent-gov/lexicon.yaml`

```yaml
version: 1
en:
  stages:
    0x05-PRD:
      - "Production-verified enterprise release"
  semantic_verbs:
    feat:
      - "ships governed product capabilities"
  phrases:
    provenance_prefix: "Engineered"
    merkle_clause: "and sealed with AST/Spec Merkle proof {proof}"
```
