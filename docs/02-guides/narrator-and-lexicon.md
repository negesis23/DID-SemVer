---
title: Deterministic NLG Narrator & Lexicon
description: Deep guide to DID-SemVer's Deterministic NLG Narrator, DidSemVer.explain(), didsemver_narrate, English/Indonesian localization, concise/narrative modes, lexicon overrides, and NarratorConfig.
status: stable
owner: "@didsemver/core-engineers"
last_reviewed: 2026-12-11
tags: [guides, narrator, nlg, lexicon, localization]
hide:
  - footer
---

# Deterministic NLG Narrator & Lexicon

Dual-Layer DID-SemVer vectors pack rich cryptographic and governance metadata into a compact string, but humans reading release notes, Pull Requests, or status dashboards need clear prose. **DID-SemVer** (`v0.1.0`) includes a **Deterministic NLG Narrator** (`narrate_version`) that translates any DID-SemVer vector into natural, non-LLM, reproducible release prose without external API calls.

---

## 1. How Determinism Works

Unlike LLM-generated summaries that vary between runs, the NLG Narrator is **100% deterministic**:

1. It builds a seed from the full Layer-2 vector and AST/Spec Merkle proof: `f"{ver.format()}:{ver.ast_proof}"`.
2. When a lexicon entry (such as `stages.0x02-ALP` or `semantic_verbs.feat`) provides multiple phrasing variants, it hashes the seed with SHA-256 (`:stage`, `:verb`) to pick the exact same variant every time for that version and Merkle proof.
3. If a `GovernanceSnapshot` is available, it enriches rule IDs (`K3` specs and `K2` invariants) with their human-readable titles, lists affected `FEAT_*` modules, includes ticket/branch/commit provenance, and reports verified `ExecEvidence` check counts.

---

## 2. Calling the Narrator

### Via MCP (`didsemver_narrate`)

AI agents and IDE integrations can call the `didsemver_narrate` MCP tool:

```json
{
  "name": "didsemver_narrate",
  "arguments": {
    "root": ".",
    "lang": "en",
    "mode": "narrative"
  }
}
```

- `root` (optional): Project root directory (defaults to current workspace).
- `vector` (optional): Any Layer-2 DID-SemVer vector string to narrate. If omitted, narrates the project's current live `GovernanceSnapshot.version`.
- `lang` (optional): `"en"` (English) or `"id"` (Indonesian). Defaults to `narrator.default_lang`.
- `mode` (optional): `"concise"` or `"narrative"`. Defaults to `narrator.default_mode`.

### Via Python API (`DidSemVer.explain()`)

Every `DidSemVer` instance exposes `.explain()`:

```python
from pathlib import Path
from didsemver.adapters.analysis.scanner import scan_governance

root = Path(".")
snap = scan_governance(root)

# Full narrative in English (default)
print(snap.version.explain(snap=snap, project_root=root, lang="en", mode="narrative"))

# One-line concise summary in Indonesian
print(snap.version.explain(snap=snap, project_root=root, lang="id", mode="concise"))
```

### Automatic Usage in Releases

Both `didsemver changelog` and `didsemver git release-notes` (as well as `didsemver git release`) automatically call `narrate_version(..., mode="narrative")` to render the narrative header in `CHANGELOG.md` and `RELEASE_NOTES.md`.

---

## 3. Languages (`en` / `id`) and Modes (`concise` / `narrative`)

### Languages

- **`en` (English)**: Built-in stage intros, semantic verbs (`feat`, `fix`, `sec`, `perf`, `refactor`, `test`, `docs`, `build`, `ci`, `chore`, `revert`, `style`, `release`, `breaking`, `default`), connectors, and provenance/governance clauses.
- **`id` (Indonesian)**: Full parallel lexicon (`"Draf arsitektur awal"`, `"Prototipe fungsional"`, `"menghadirkan kapabilitas fitur baru"`, `"disegel secara kriptografis melalui Merkle proof {proof}"`, etc.).

### Output Modes

- **`concise`**: Produces a single crisp sentence using `concise_template`:
  ```text
  Security-audited alpha build v0.1.0-0x02-ALP delivers new functional capabilities across FEAT_BILLING — delivering Idempotent Charge (BILL-02.1) while maintaining backward compatibility, sealed via Merkle proof 9f4a2c.
  ```
- **`narrative`**: Produces a multi-sentence executive summary using `narrative_template`, adding ticket/branch/commit provenance (`Developed under ticket ... on branch ... (commit ...)`), Meta-Kernel/Architectural Invariant versions (`K1`/`K2`), enforced K2 invariant titles, verified execution check counts (`ExecEvidence`), and the Merkle proof.

---

## 4. Configuring `NarratorConfig` in `.agent-gov/config.yaml`

Customize default narrator behavior for your repository under the `narrator:` key in `.agent-gov/config.yaml`:

```yaml
narrator:
  default_lang: en                # "en" or "id"
  default_mode: narrative         # "concise" or "narrative"
  max_inline_items: 2             # Max K3 specs / K2 invariants listed inline before summarizing ("and N additional ...")
  include_rule_ids: true          # Format as "Title (RULE-ID)" when true, or "Title" only when false
  lexicon_override_path: .agent-gov/lexicon.yaml
  custom_lexicon: {}              # Optional inline dictionary deep-merged on top of lexicon_override_path
```

### Precedence Order

When `load_lexicon` resolves phrases, it deep-merges dictionaries in this order (later wins):

1. Built-in `didsemver/resources/lexicon.yaml`
2. File at `narrator.lexicon_override_path` (default `.agent-gov/lexicon.yaml`)
3. Inline `narrator.custom_lexicon` in `.agent-gov/config.yaml`

---

## 5. Customizing `.agent-gov/lexicon.yaml`

Create `.agent-gov/lexicon.yaml` to tailor stage descriptions, semantic verbs, or templates to your organization's voice without modifying DID-SemVer's package files. Because `load_lexicon` performs a **deep merge**, you only need to specify the keys you want to override:

```yaml
version: 1
en:
  stages:
    0x05-PRD:
      - "Bank-grade production release"
      - "Audited enterprise production release"
  semantic_verbs:
    sec:
      - "hardens cryptographic and zero-trust boundaries"
  phrases:
    concise_template: "{stage_intro} v{short_version} {semantic_verb}{scope_clause}{spec_clause}{breaking_suffix} [Merkle: {proof}]."
```

### Supported Template Placeholders

| Template | Available Placeholders |
| :--- | :--- |
| `concise_template` | `{stage_intro}`, `{short_version}`, `{semantic_verb}`, `{scope_clause}`, `{spec_clause}`, `{breaking_suffix}`, `{proof}` |
| `narrative_template` | All `concise_template` placeholders plus `{provenance_sentence}`, `{governance_sentence}` |

---

## Related Guides

- [Sovereign Git & Conventional Releases](sovereign-git-releases.md)
- [MCP & Multi-CLI Plugins](mcp-and-plugins.md)
- [Dual-Layer DID-SemVer Explanation](../04-explanation/dual-layer-semver.md)
