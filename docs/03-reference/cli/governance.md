---
title: "CLI: Governance"
description: Complete CLI reference for didsemver governance, compilation, integrity, and diagnostic commands.
status: stable
owner: "@didsemver/docs-maintainers"
last_reviewed: 2026-12-10
tags: [reference, cli, governance]
hide:
  - footer
---

# CLI Commands: Governance

All commands below accept the global flags `--root <path>` (default `.`) and `--json`.

---

## `didsemver init`

Initialize `.agent-gov/` governance workspace, Ed25519 keys, `LEAN_INDEX.md`, and the `FEAT_CORE` module, then run an initial `compile_and_bump`.

```text
usage: didsemver init [-h] [--root ROOT] [--json]
                      [--profile {cli,embedded,frontend,fullstack,game,generic,ml-ai,systems,web-api}]
                      [--force]
```

| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--profile` | `choice` | `generic` | Governance profile (`cli`, `embedded`, `frontend`, `fullstack`, `game`, `generic`, `ml-ai`, `systems`, `web-api`). |
| `--force` | `flag` | `false` | Overwrite existing governance templates. |

**Exit code**: `0` on success.

---

## `didsemver validate`

Read-only gatekeeper validation (zero mutation of `MANIFEST.lock`, `LEDGER.jsonl`, or version).

```text
usage: didsemver validate [-h] [--root ROOT] [--json] [--stage STAGE] [--strict]
```

| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--stage` | `str` | `None` | Target stage code to evaluate (e.g., `0x01-PRT`, `0x02-ALP`, `0x03-BET`, `0x04-RCD`, `0x05-PRD`). |
| `--strict` | `flag` | `false` | Exit `1` if any `BLOCKER` violation is found. Without `--strict`, exits `0` even when blocked. |

---

## `didsemver status`

Alias for `didsemver validate`. Performs read-only governance status and gate evaluation with identical flags and output fields (`ok`, `gatekeeper_passed`, `readonly: true`, `short_version`, `gov_digest`, `stage`, `reason`, `violations`).

```text
usage: didsemver status [-h] [--root ROOT] [--json] [--stage STAGE] [--strict]
```

| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--stage` | `str` | `None` | Target stage code to evaluate. |
| `--strict` | `flag` | `false` | Exit `1` if any `BLOCKER` violation is found. |

---

## `didsemver compile`

Evaluate stage gates, sign `MANIFEST.lock` with Ed25519, append to `LEDGER.jsonl`, and bump Dual-Layer DID-SemVer.

```text
usage: didsemver compile [-h] [--root ROOT] [--json] [--stage STAGE]
                         [--bump {MAJOR,MINOR,PATCH}] [--strict] [--dry-run]
```

| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--stage` | `str` | `None` | Promote to target stage code. |
| `--bump` | `choice` | `None` | Override automatic Conventional-Commit SemVer bump (`MAJOR`, `MINOR`, `PATCH`). |
| `--strict` | `flag` | `false` | Exit `1` if gatekeeper fails. |
| `--dry-run` | `flag` | `false` | Compute next version without mutating files. |

---

## `didsemver promote`

Promote governance stage and compile signed `MANIFEST.lock`.

```text
usage: didsemver promote [-h] [--root ROOT] [--json] [--stage STAGE_OPT] [stage]
```

| Argument / Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `stage` | `positional` | `None` | Target stage code (e.g., `0x01-PRT`, `0x02-ALP`, `0x03-BET`, `0x04-RCD`, `0x05-PRD`). |
| `--stage STAGE_OPT` | `str` | `None` | Flag alias for positional `stage`. One of `stage` or `--stage` is required. |

**Exit code**: `0` if `gatekeeper_passed`, `1` if blocked.

---

## `didsemver demote`

Demote governance stage to a lower stage with a mandatory audit reason recorded in `LEDGER.jsonl`.

```text
usage: didsemver demote [-h] [--root ROOT] [--json] [--stage STAGE_OPT] --reason REASON [stage]
```

| Argument / Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `stage` | `positional` | `None` | Target lower stage code (e.g., `0x03-BET`). |
| `--stage STAGE_OPT` | `str` | `None` | Flag alias for positional `stage`. |
| `--reason REASON` | `str` | *required* | Mandatory audit reason for stage demotion. |

**Exit code**: `0` if target stage is reached, `1` otherwise.

---

## `didsemver diff`

Compare live governance rules and source Merkle root against signed `MANIFEST.lock`.

```text
usage: didsemver diff [-h] [--root ROOT] [--json]
```

Emits JSON with `has_manifest`, `merkle_changed`, `manifest_merkle`, `live_merkle`, `added_rules`, `removed_rules`, `modified_rules`, and `stage_delta`.

---

## `didsemver blast-radius`

Compute transitive reverse-dependency blast radius for a Rule ID.

```text
usage: didsemver blast-radius [-h] [--root ROOT] [--json] rule_id
```

| Argument | Type | Description |
| :--- | :--- | :--- |
| `rule_id` | `positional` | Rule ID to analyze (e.g., `SEC-01.1`, `CORE-01.1`). |

---

## `didsemver doctor`

Diagnose governance anomalies, orphan `features.json` entries, signing keys, and git hooks.

```text
usage: didsemver doctor [-h] [--root ROOT] [--json] [--fix] [--reset-baseline RESET_BASELINE]
```

| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--fix` | `flag` | `false` | Auto-repair safe anomalies (e.g., orphan `features.json` records). |
| `--reset-baseline` | `str` | `None` | Reset `baseline_source_merkle` for the named feature. |

**Exit code**: `0` if `healthy`, `1` if anomalies remain.

---

## `didsemver export`

Export a verifiable governance audit bundle (`.zip`), strictly excluding private Ed25519 keys.

```text
usage: didsemver export [-h] [--root ROOT] [--json] [--output OUTPUT]
```

| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--output` | `str` | `None` | Output `.zip` file path (defaults to `.agent-gov/export-<digest>.zip`). |

**Exit code**: `0` on success, `1` on failure.

---

## `didsemver verify`

Verify Ed25519 `MANIFEST.lock` signature and `LEDGER.jsonl` hash-chain integrity.

```text
usage: didsemver verify [-h] [--root ROOT] [--json]
```

**Exit code**: `0` if `manifest_state == "valid"` and `ledger_problems` is empty; `1` otherwise.

---

## `didsemver resolve`

Resolve a Layer-1 short SemVer, 6-char `gov_digest`, or full Layer-2 vector to its full vector and narrated summaries (`human_summary`, `human_narrative`).

```text
usage: didsemver resolve [-h] [--root ROOT] [--json] query
```

| Argument | Type | Description |
| :--- | :--- | :--- |
| `query` | `positional` | Short SemVer (e.g., `0.1.0-drf.1`), 6-char `gov_digest`, or full vector. |

**Exit code**: `0` if found, `1` if not found.

---

## `didsemver learn`

Record a recurring agent mistake as a permanent K2 architectural invariant rule.

```text
usage: didsemver learn [-h] [--root ROOT] [--json] --id ID --title TITLE
                       --pattern PATTERN --message MESSAGE [--kind {pattern,call}]
```

| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--id` | `str` | *required* | Unique Rule ID (e.g., `LRN-10`). |
| `--title` | `str` | *required* | Rule title. |
| `--pattern` | `str` | *required* | Forbidden regex (`pattern`) or function name (`call`). |
| `--message` | `str` | *required* | Violation message shown when triggered. |
| `--kind` | `choice` | `pattern` | Match kind: `pattern` or `call`. |

---

## `didsemver index`

Generate the `<400`-token `.agent-gov/LEAN_INDEX.md` anchor file for AI context injection.

```text
usage: didsemver index [-h] [--root ROOT] [--json]
```

---

## `didsemver keys`

Manage Ed25519 governance signing keys in `.agent-gov/.keys/` and `.agent-gov/trust/`.

```text
usage: didsemver keys [-h] [--root ROOT] [--json] {init,status}
```

| Argument | Choices | Description |
| :--- | :--- | :--- |
| `key_cmd` | `init`, `status` | `init` generates a new Ed25519 keypair and returns `key_id`; `status` reports `initialized`, `key_ids`, and `public_key` (exits `1` if uninitialized). |

---

## `didsemver changelog`

Generate Keep-a-Changelog + Conventional Commits `CHANGELOG.md` enriched with `human_narrative`.

```text
usage: didsemver changelog [-h] [--root ROOT] [--json] [--stdout]
```

| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--stdout` | `flag` | `false` | Print generated changelog to `stdout` without writing `CHANGELOG.md`. |

---

## `didsemver docs`

Generate human- and machine-readable governance documentation in `docs/`, `llms.txt`, `llms-full.txt`, and `.well-known/agent.json`.

```text
usage: didsemver docs [-h] [--root ROOT] [--json]
```
