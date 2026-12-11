---
title: "CLI: Lifecycle"
description: Complete CLI reference for didsemver feature lifecycle, rule authoring, and governance document commands (ADR, PRD, RFC, SOP).
status: stable
owner: "@didsemver/docs-maintainers"
last_reviewed: 2026-12-10
tags: [reference, cli, lifecycle]
hide:
  - footer
---

# CLI Commands: Lifecycle

All commands below accept the global flags `--root <path>` (default `.`) and `--json`.

---

## `didsemver add-feature`

Scaffold a new `FEAT_*` specification directory with anti-collision rule prefixing and a recorded `baseline_source_merkle`.

```text
usage: didsemver add-feature [-h] [--root ROOT] [--json] [--force] name
```

| Argument / Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `name` | `positional` | *required* | Feature name (e.g., `BILLING` or `FEAT_BILLING`). |
| `--force` | `flag` | `false` | Overwrite existing feature files and refresh baseline Merkle. |

---

## `didsemver list-features`

List all `FEAT_*` modules with lifecycle status (`active` / `deprecated` / `archived`), rule counts, and bound file metrics.

```text
usage: didsemver list-features [-h] [--root ROOT] [--json]
```

---

## `didsemver deprecate-feature`

Mark a `FEAT_*` module as `deprecated` in `features.json` without breaking historical ledger records.

```text
usage: didsemver deprecate-feature [-h] [--root ROOT] [--json] name
```

| Argument | Type | Description |
| :--- | :--- | :--- |
| `name` | `positional` | Feature name to deprecate. |

---

## `didsemver remove-feature`

Archive or permanently purge a `FEAT_*` module after checking reverse dependencies.

```text
usage: didsemver remove-feature [-h] [--root ROOT] [--json] [--purge] [--force] name
```

| Argument / Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `name` | `positional` | *required* | Feature name to archive or purge. |
| `--purge` | `flag` | `false` | Permanently delete the feature directory instead of archiving to `.agent-gov/archive/`. |
| `--force` | `flag` | `false` | Force removal even if other rules depend on it. |

**Exit code**: `0` on success, `1` if blocked by reverse dependencies without `--force`.

---

## `didsemver add-rule`

Append a structured `[RULE: ...]` YAML block to an existing feature's `SPECS.md`.

```text
usage: didsemver add-rule [-h] [--root ROOT] [--json] --feature FEATURE --id ID
                          --title TITLE [--target TARGET] [--files [FILES ...]]
                          [--tests [TESTS ...]] [--symbols [SYMBOLS ...]]
                          [--verify-cmd VERIFY_CMD] [--risk RISK]
```

| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--feature` | `str` | *required* | Target feature name (e.g., `BILLING` or `FEAT_BILLING`). |
| `--id` | `str` | *required* | Unique Rule ID (e.g., `BILL-02.1`). |
| `--title` | `str` | *required* | Human-readable rule title. |
| `--target` | `str` | `""` | Target behavior description. |
| `--files` | `str[]` | `[]` | Bound implementation file paths. |
| `--tests` | `str[]` | `[]` | Bound test file paths. |
| `--symbols` | `str[]` | `[]` | Required AST/Lexer symbols. |
| `--verify-cmd` | `str` | `""` | Verification command (must use `allow_verify_cmds`). |
| `--risk` | `str` | `""` | Potential risk string (e.g., `'HIGH: Race condition on checkout'`). |

---

## `didsemver add-adr`

Create a version-bound Architecture Decision Record (`ADR-NNN`) in `.agent-gov/02_ARCH_INVARIANTS/ADR/`.

```text
usage: didsemver add-adr [-h] [--root ROOT] [--json] [--context CONTEXT]
                         [--decision DECISION] [--consequences CONSEQUENCES]
                         [--depends [DEPENDS ...]] title
```

| Argument / Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `title` | `positional` | *required* | Decision title (e.g., `Use Ed25519 for manifest signing`). |
| `--context` | `str` | `""` | Architectural context. |
| `--decision` | `str` | `""` | Chosen decision. |
| `--consequences` | `str` | `""` | Trade-offs and consequences. |
| `--depends` | `str[]` | `[]` | Referenced Rule IDs. |

---

## `didsemver add-prd`

Create a Product Requirements Document (`PRD.md`) at project or feature level.

```text
usage: didsemver add-prd [-h] [--root ROOT] [--json] [--feature FEATURE]
                         [--problem PROBLEM] [--users USERS]
                         [--metrics [METRICS ...]] title
```

| Argument / Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `title` | `positional` | *required* | Product or feature title. |
| `--feature` | `str` | `""` | Optional feature scope (e.g., `BILLING`). |
| `--problem` | `str` | `""` | Problem statement. |
| `--users` | `str` | `""` | Target users. |
| `--metrics` | `str[]` | `None` | Success metrics list. |

---

## `didsemver add-rfc`

Create a numbered Request for Comments (`RFC-NNN`) proposal.

```text
usage: didsemver add-rfc [-h] [--root ROOT] [--json] [--summary SUMMARY]
                         [--motivation MOTIVATION] [--proposal PROPOSAL]
                         [--status {draft,review,accepted,rejected}] title
```

| Argument / Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `title` | `positional` | *required* | RFC title. |
| `--summary` | `str` | `""` | Executive summary. |
| `--motivation` | `str` | `""` | Motivation. |
| `--proposal` | `str` | `""` | Technical proposal. |
| `--status` | `choice` | `draft` | RFC status (`draft`, `review`, `accepted`, `rejected`). |

---

## `didsemver add-sop`

Create a numbered Standard Operating Procedure / Runbook (`SOP-NNN`).

```text
usage: didsemver add-sop [-h] [--root ROOT] [--json] [--trigger TRIGGER]
                         [--steps [STEPS ...]] [--rollback ROLLBACK] title
```

| Argument / Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `title` | `positional` | *required* | SOP / Runbook title. |
| `--trigger` | `str` | `""` | Operational trigger. |
| `--steps` | `str[]` | `None` | Ordered procedure steps. |
| `--rollback` | `str` | `""` | Rollback procedure. |
