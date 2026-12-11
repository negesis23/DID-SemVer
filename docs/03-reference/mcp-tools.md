---
title: MCP Tools Reference
description: Complete reference for all 30 JSON-RPC 2.0 MCP tools exposed by didsemver mcp, including parameters, aliases, payloads, and responses.
status: stable
owner: "@didsemver/core-engineers"
last_reviewed: 2026-12-10
tags: [reference, mcp, json-rpc]
hide:
  - footer
---

# MCP Tools Reference

DID-SemVer v0.1.0 exposes **30** JSON-RPC 2.0 tools over newline-delimited stdio via `didsemver mcp`.

## Protocol & Handshake

- **Protocol Version**: `2024-11-05`
- **Server Info**: `{"name": "didsemver-mcp", "version": "0.1.0"}`
- **Supported Methods**: `initialize`, `notifications/initialized`, `tools/list`, `tools/call`
- **Standard Error Codes**: `-32600` (Invalid Request), `-32601` (Method not found), `-32000` (Tool execution error)

```json
{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}
```

All `tools/call` requests accept an optional `root` (`string`) parameter that defaults to the working directory passed to `didsemver mcp --root <path>`. Tool responses are wrapped in MCP text content: `result.content[0].text` containing serialized JSON.

---

## Tool Catalog Summary (30 Tools)

| Category | Tools |
| :--- | :--- |
| **Governance & Integrity** | `didsemver_scan`, `didsemver_resolve`, `didsemver_validate`, `didsemver_compile_bump`, `didsemver_demote`, `didsemver_verify_integrity`, `didsemver_diff`, `didsemver_doctor`, `didsemver_blast_radius` |
| **Lifecycle & Specs** | `didsemver_list_features`, `didsemver_add_feature`, `didsemver_update_feature_spec`, `didsemver_add_rule`, `didsemver_check_tasks`, `didsemver_deprecate_feature`, `didsemver_remove_feature` |
| **Governance Docs & Narration** | `didsemver_add_prd`, `didsemver_add_rfc`, `didsemver_add_sop`, `didsemver_add_adr`, `didsemver_generate_docs`, `didsemver_narrate` |
| **Learning, Swarm & Hooks** | `didsemver_learn_invariant`, `didsemver_lease`, `didsemver_adopt`, `didsemver_dispatch_subagent`, `didsemver_promote_pipeline`, `didsemver_capture_memory`, `didsemver_telemetry_tail`, `didsemver_hook_gate` |

---

## Governance & Integrity Tools

### 1. `didsemver_scan`

Scan `.agent-gov/` + source AST and return Dual-Layer DID-SemVer, violations, and Merkle root.

- **Required**: *none*
- **Parameters**:
  - `root` (`string`, optional): Project root directory.
  - `stage` (`string`, optional): Target stage code to evaluate (e.g., `"0x02-ALP"`).
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/call",
    "params": {
      "name": "didsemver_scan",
      "arguments": {"root": ".", "stage": "0x02-ALP"}
    }
  }
  ```
- **Response Fields**: `short_version`, `gov_digest`, `version`, `human_summary` (concise narration), `profile`, `manifest_state`, `merkle_root`, `gatekeeper_passed`, `features`, `rules_count`, `violations`.

### 2. `didsemver_resolve`

Resolve a Layer-1 short SemVer, 6-char `gov_digest`, or full Layer-2 vector to its full metadata and prose narration.

- **Required**: `query` (or alias `identifier` / `version`)
- **Parameters**:
  - `root` (`string`, optional): Project root directory.
  - `query` (`string`): Short SemVer (e.g., `"1.2.0-bet.1"`), 6-char `gov_digest`, or full vector.
  - `identifier` (`string`, alias for `query`)
  - `version` (`string`, alias for `query`)
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {
      "name": "didsemver_resolve",
      "arguments": {"query": "0.1.0-drf.1"}
    }
  }
  ```
- **Response Fields**: `found` (`bool`), `source` (`"MANIFEST.lock"` | `"VERSION_LEDGER.md"` | `"live_scan"`), `short_version`, `gov_digest`, `vector`, `merkle_root` (when from `MANIFEST.lock`), `human_summary`, `human_narrative` (or `error` when `found: false`).

### 3. `didsemver_validate`

Read-only stage-gate evaluation (AST, stubs, K2 invariants, assertions) with zero mutation.

- **Required**: *none*
- **Parameters**:
  - `root` (`string`, optional)
  - `stage` (`string`, optional): Target stage to evaluate.
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 4,
    "method": "tools/call",
    "params": {
      "name": "didsemver_validate",
      "arguments": {"stage": "0x03-BET"}
    }
  }
  ```
- **Response Fields**: `gatekeeper_passed`, `reason`, `violations`.

### 4. `didsemver_compile_bump`

Run gatekeeper compilation, sign `MANIFEST.lock` with Ed25519, and append hash-chained `LEDGER.jsonl`.

- **Required**: *none*
- **Parameters**:
  - `root` (`string`, optional)
  - `stage` (`string`, optional): Target stage to promote to.
  - `bump_override` (`string`, optional, enum `["MAJOR", "MINOR", "PATCH"]`): Override SemVer bump.
  - `dry_run` (`boolean`, optional, default `false`): Compute next version without writing files.
  - `strict` (`boolean`, optional): Schema flag accepted for parity with CLI.
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 5,
    "method": "tools/call",
    "params": {
      "name": "didsemver_compile_bump",
      "arguments": {"stage": "0x02-ALP", "bump_override": "MINOR", "dry_run": false}
    }
  }
  ```
- **Response Fields**: `short_version`, `gov_digest`, `version`, `human_summary`, `gatekeeper_passed`, `merkle_root`, `violations`.

### 5. `didsemver_demote`

Demote governance stage to a lower stage (e.g., `0x03-BET`) with a mandatory audit reason in `LEDGER.jsonl`.

- **Required**: `stage`, `reason`
- **Parameters**:
  - `root` (`string`, optional)
  - `stage` (`string`, required): Target lower stage code.
  - `reason` (`string`, required): Audit reason recorded in `LEDGER.jsonl`.
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 6,
    "method": "tools/call",
    "params": {
      "name": "didsemver_demote",
      "arguments": {"stage": "0x02-ALP", "reason": "Regression found in checkout integration"}
    }
  }
  ```
- **Response Fields**: `ok`, `short_version`, `gov_digest`, `stage`, `reason`.

### 6. `didsemver_verify_integrity`

Verify Ed25519 `MANIFEST.lock` signature and `LEDGER.jsonl` hash-chain integrity.

- **Required**: *none*
- **Parameters**: `root` (`string`, optional)
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 7,
    "method": "tools/call",
    "params": {"name": "didsemver_verify_integrity", "arguments": {}}
  }
  ```
- **Response Fields**: `manifest_state`, `ledger_chain_ok`, `ledger_problems`.

### 7. `didsemver_diff`

Compare live governance rules and source Merkle against `MANIFEST.lock`.

- **Required**: *none*
- **Parameters**: `root` (`string`, optional)
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 8,
    "method": "tools/call",
    "params": {"name": "didsemver_diff", "arguments": {}}
  }
  ```
- **Response Fields**: `has_manifest`, `merkle_changed`, `manifest_merkle`, `live_merkle`, `added_rules`, `removed_rules`, `modified_rules`, `stage_delta`.

### 8. `didsemver_doctor`

Diagnose and optionally repair governance anomalies.

- **Required**: *none*
- **Parameters**:
  - `root` (`string`, optional)
  - `fix` (`boolean`, optional, default `false`): Auto-repair safe anomalies (e.g., orphan `features.json` entries).
  - `reset_baseline_feature` (`string`, optional): Reset `baseline_source_merkle` for a specific feature.
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 9,
    "method": "tools/call",
    "params": {"name": "didsemver_doctor", "arguments": {"fix": true}}
  }
  ```
- **Response Fields**: `healthy`, `issues`, `repairs`, `baseline_reset` (when `reset_baseline_feature` is set).

### 9. `didsemver_blast_radius`

Compute transitive reverse-dependency blast radius for a Rule-ID.

- **Required**: `rule_id`
- **Parameters**:
  - `root` (`string`, optional)
  - `rule_id` (`string`, required): Target Rule ID (e.g., `"CORE-01.1"`).
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 10,
    "method": "tools/call",
    "params": {"name": "didsemver_blast_radius", "arguments": {"rule_id": "CORE-01.1"}}
  }
  ```
- **Response Fields**: `rule_id`, `direct_dependents`, `transitive_dependents`, `affected_features`, `affected_files`, `total_impacted_rules`.

---

## Lifecycle & Specification Tools

### 10. `didsemver_list_features`

List all `FEAT_*` modules with lifecycle status, rule counts, and bound file metrics.

- **Required**: *none*
- **Parameters**: `root` (`string`, optional)
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 11,
    "method": "tools/call",
    "params": {"name": "didsemver_list_features", "arguments": {}}
  }
  ```
- **Response Fields**: `features` (list of feature metadata dicts with `feature`, `status`, `rules_count`, `files_count`, `tests_count`).

### 11. `didsemver_add_feature`

Scaffold a new `FEAT_*` module with optional full spec bindings so zero manual `SPECS.md` editing is needed.

- **Required**: `feature_name` (or alias `name` / `feature`)
- **Parameters**:
  - `root` (`string`, optional)
  - `feature_name` (`string`, aliases: `name`, `feature`): Feature name (e.g., `"AUTH"` or `"FEAT_AUTH"`).
  - `files` (`string[]`, optional): Bound implementation file paths.
  - `tests` (`string[]`, optional): Bound test file paths.
  - `symbols` (`string[]`, optional): Required AST/Lexer symbol names.
  - `verify_cmd` (`string`, optional): Verification command.
  - `constraint` (`string`, optional): Rule constraint text.
  - `verification` (`string`, optional): Verification description.
  - `depends` (`string[]`, optional): Dependent Rule IDs.
  - `ears` (`string[]`, optional): EARS requirements (`WHEN ... THE SYSTEM SHALL ...`).
  - `branch` (`string`, optional): Associated git branch.
  - `issue` (`string`, optional): Associated issue/ticket ID.
  - `potential_risk` (`object`, optional): Risk object (`level`, `summary`, `mitigation`).
  - `force` (`boolean`, optional): Overwrite existing feature templates.
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 12,
    "method": "tools/call",
    "params": {
      "name": "didsemver_add_feature",
      "arguments": {
        "feature_name": "BILLING",
        "files": ["src/billing/checkout.py"],
        "tests": ["tests/test_checkout.py"],
        "symbols": ["process_payment"],
        "verify_cmd": "pytest tests/test_checkout.py"
      }
    }
  }
  ```
- **Response Fields**: `created_files` (list of created file paths).

### 12. `didsemver_update_feature_spec`

Update an existing `FEAT_*` `SPECS.md` YAML block (`impl.files`, `impl.tests`, `impl.symbols`, `verify.cmd`, `constraint`, `ears`, `potential_risk`, checkboxes) without manual file editing.

- **Required**: `feature_name` (or alias `name` / `feature`)
- **Parameters**:
  - `root` (`string`, optional)
  - `feature_name` (`string`, aliases: `name`, `feature`)
  - `rule_id` (`string`, optional): Specific Rule ID to update (defaults to primary rule).
  - `files`, `tests`, `symbols`, `verify_cmd`, `constraint`, `verification`, `depends`, `ears`, `branch`, `issue`, `potential_risk` (all optional)
  - `check_specs` (`boolean`, optional, default `false`): Mark `[ ]` checkboxes as `[x]` in `spec_file`.
  - `spec_file` (`string`, optional, default `"SPECS.md"`): Target spec filename inside the feature directory.
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 13,
    "method": "tools/call",
    "params": {
      "name": "didsemver_update_feature_spec",
      "arguments": {
        "feature_name": "BILLING",
        "verify_cmd": "pytest -q tests/test_checkout.py",
        "check_specs": true
      }
    }
  }
  ```
- **Response Fields**: `ok`, `feature`, `spec_file`, `rule_id`, `updated_fields`.

### 13. `didsemver_add_rule`

Append a structured `[RULE: ...]` YAML block to an existing `FEAT_*` spec file without manual markdown editing.

- **Required**: `feature_name` (or alias `name` / `feature`), `rule_id`, `title`
- **Parameters**:
  - `root` (`string`, optional)
  - `feature_name` (`string`, aliases: `name`, `feature`)
  - `rule_id` (`string`, required): Unique Rule ID (e.g., `"BILL-02.1"`).
  - `title` (`string`, required): Rule title.
  - `target` (`string`, optional): Target description.
  - `files`, `tests`, `symbols` (`string[]`, optional)
  - `verify_cmd` (`string`, optional)
  - `potential_risk` (`object`, optional)
  - `spec_file` (`string`, optional, default `"SPECS.md"`)
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 14,
    "method": "tools/call",
    "params": {
      "name": "didsemver_add_rule",
      "arguments": {
        "feature_name": "BILLING",
        "rule_id": "BILL-02.1",
        "title": "Idempotent webhook handler",
        "files": ["src/billing/webhooks.py"]
      }
    }
  }
  ```
- **Response Fields**: `ok`, `feature`, `rule_id`, `spec_file`.

### 14. `didsemver_check_tasks`

Mark `[ ]` -> `[x]` in `FEAT_*/TASKS.md` and `SPECS.md` cleanly via MCP before `0x04-RCD` promotion.

- **Required**: `feature_name` (or alias `name` / `feature`)
- **Parameters**:
  - `root` (`string`, optional)
  - `feature_name` (`string`, aliases: `name`, `feature`)
  - `tasks` (`string[]`, optional): Specific task substrings to check.
  - `all_tasks` (`boolean`, optional, default `true`): Check all open tasks when `tasks` is omitted.
  - `check_specs` (`boolean`, optional, default `true`): Also check checkboxes in `SPECS.md`.
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 15,
    "method": "tools/call",
    "params": {
      "name": "didsemver_check_tasks",
      "arguments": {"feature_name": "BILLING", "all_tasks": true, "check_specs": true}
    }
  }
  ```
- **Response Fields**: `ok`, `feature`, `checked_count`, `files_updated`.

### 15. `didsemver_deprecate_feature`

Mark a `FEAT_*` module as deprecated without breaking historical ledger records.

- **Required**: `feature_name` (or alias `name` / `feature`)
- **Parameters**: `root` (`string`, optional), `feature_name` (`string`, aliases: `name`, `feature`)
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 16,
    "method": "tools/call",
    "params": {"name": "didsemver_deprecate_feature", "arguments": {"feature_name": "LEGACY_API"}}
  }
  ```
- **Response Fields**: `ok`, `feature`, `status`.

### 16. `didsemver_remove_feature`

Archive or purge a `FEAT_*` module after checking reverse dependencies.

- **Required**: `feature_name` (or alias `name` / `feature`)
- **Parameters**:
  - `root` (`string`, optional)
  - `feature_name` (`string`, aliases: `name`, `feature`)
  - `archive` (`boolean`, optional, default `true`): Move to `.agent-gov/archive/` instead of deleting permanently.
  - `force` (`boolean`, optional, default `false`): Remove even if other rules depend on it.
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 17,
    "method": "tools/call",
    "params": {"name": "didsemver_remove_feature", "arguments": {"feature_name": "LEGACY_API", "archive": true}}
  }
  ```
- **Response Fields**: `ok`, `feature`, `action`, `path` (or `blocked_by` if reverse dependencies exist).

---

## Governance Documents & Narration Tools

### 17. `didsemver_add_prd`

Create a Product Requirements Document (`PRD.md`).

- **Required**: `title`
- **Parameters**: `root` (`string`, optional), `title` (`string`), `feature_name` (`string`, optional), `problem` (`string`, optional), `users` (`string`, optional).
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 18,
    "method": "tools/call",
    "params": {
      "name": "didsemver_add_prd",
      "arguments": {"title": "Checkout V2", "feature_name": "BILLING", "problem": "High cart drop-off"}
    }
  }
  ```
- **Response Fields**: `ok`, `path`, `title`.

### 18. `didsemver_add_rfc`

Create a numbered RFC proposal (`RFC-NNN`).

- **Required**: `title`
- **Parameters**: `root` (`string`, optional), `title` (`string`), `summary` (`string`, optional), `proposal` (`string`, optional), `status` (`string`, optional, default `"draft"`).
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 19,
    "method": "tools/call",
    "params": {
      "name": "didsemver_add_rfc",
      "arguments": {"title": "Async Webhook Queue", "status": "draft"}
    }
  }
  ```
- **Response Fields**: `ok`, `path`, `rfc_number`, `title`.

### 19. `didsemver_add_sop`

Create a numbered SOP/Runbook (`SOP-NNN`).

- **Required**: `title`
- **Parameters**: `root` (`string`, optional), `title` (`string`), `trigger` (`string`, optional), `rollback` (`string`, optional).
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 20,
    "method": "tools/call",
    "params": {
      "name": "didsemver_add_sop",
      "arguments": {"title": "Key Rotation Procedure", "trigger": "Quarterly rotation"}
    }
  }
  ```
- **Response Fields**: `ok`, `path`, `sop_number`, `title`.

### 20. `didsemver_add_adr`

Create a version-bound Architecture Decision Record (`ADR-NNN`).

- **Required**: `title`
- **Parameters**: `root` (`string`, optional), `title` (`string`), `context` (`string`, optional), `decision` (`string`, optional), `consequences` (`string`, optional).
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 21,
    "method": "tools/call",
    "params": {
      "name": "didsemver_add_adr",
      "arguments": {"title": "Use Ed25519 Signatures", "decision": "Sign MANIFEST.lock with Ed25519"}
    }
  }
  ```
- **Response Fields**: `ok`, `path`, `adr_number`, `title`.

### 21. `didsemver_generate_docs`

Generate `docs/` (`ARCHITECTURE`, `INTERFACE_REFERENCE`, `ARCH_INVARIANTS`, `SUBAGENT_CATALOG`), `llms.txt`, `llms-full.txt`, `.well-known/agent.json`, `CHANGELOG.md`, and `.agent-gov/LEAN_INDEX.md`.

- **Required**: *none*
- **Parameters**:
  - `root` (`string`, optional)
  - `include_changelog` (`boolean`, optional, default `true`)
  - `include_index` (`boolean`, optional, default `true`)
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 22,
    "method": "tools/call",
    "params": {
      "name": "didsemver_generate_docs",
      "arguments": {"include_changelog": true, "include_index": true}
    }
  }
  ```
- **Response Fields**: `ok`, `docs_files`, `changelog` (when `include_changelog: true`), `lean_index` (when `include_index: true`).

### 22. `didsemver_narrate`

Translate any Dual-Layer DID-SemVer vector (or the current project version) into polished human-readable release prose using the configurable lexicon (`lexicon.yaml`).

- **Required**: *none*
- **Parameters**:
  - `root` (`string`, optional): Project root directory (used to load `GovConfig`, `.agent-gov/lexicon.yaml`, and `GovernanceSnapshot` rule titles).
  - `vector` (`string`, optional): Explicit Dual-Layer DID-SemVer vector string to narrate. Defaults to the current project version from `scan_governance(root)`.
  - `lang` (`string`, optional, enum `["en", "id"]`): Target language. Defaults to `narrator.default_lang` (`"en"`).
  - `mode` (`string`, optional, enum `["concise", "narrative"]`): Accepted in schema; the tool returns **both** `concise` and `narrative` fields simultaneously.
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 23,
    "method": "tools/call",
    "params": {
      "name": "didsemver_narrate",
      "arguments": {"lang": "en"}
    }
  }
  ```
- **Response Fields**: `short_version`, `gov_digest`, `vector`, `concise`, `narrative`.

---

## Learning, Swarm, Adoption & Hook Tools

### 23. `didsemver_learn_invariant`

Record a recurring agent mistake as a permanent K2 invariant rule.

- **Required**: `rule_id`, `title`, `pattern`, `message`
- **Parameters**:
  - `root` (`string`, optional)
  - `rule_id` (`string`, required)
  - `title` (`string`, required)
  - `pattern` (`string`, required)
  - `message` (`string`, required)
  - `kind` (`string`, optional, default `"pattern"`): `"pattern"` or `"call"`.
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 24,
    "method": "tools/call",
    "params": {
      "name": "didsemver_learn_invariant",
      "arguments": {
        "rule_id": "LRN-01",
        "title": "Forbid eval calls",
        "pattern": "eval",
        "message": "Dynamic eval() is forbidden",
        "kind": "call"
      }
    }
  }
  ```
- **Response Fields**: `learned_file`, `rule_id`.

### 24. `didsemver_lease`

Manage multi-session file leases (`acquire`, `release`, `list`) with stale-lock auto-sweep.

- **Required**: `action` (`file_path` and `session_id` are required when `action` is `"acquire"` or `"release"`)
- **Parameters**:
  - `root` (`string`, optional)
  - `action` (`string`, required, enum `["list", "acquire", "release"]`)
  - `file_path` (`string`, optional)
  - `session_id` (`string`, optional)
  - `ttl_s` (`integer`, optional, default `300`)
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 25,
    "method": "tools/call",
    "params": {
      "name": "didsemver_lease",
      "arguments": {"action": "acquire", "file_path": "src/app.py", "session_id": "agent-1", "ttl_s": 300}
    }
  }
  ```
- **Response Fields**:
  - `action: "list"` -> `leases`
  - `action: "acquire"` -> `ok`, `message`
  - `action: "release"` -> `released`

### 25. `didsemver_adopt`

Retroactively adopt an existing brownfield codebase into `.agent-gov/` with AST discovery, baseline Merkle reset, legacy debt quarantine, and optional isolated subagents.

- **Required**: *none*
- **Parameters**:
  - `root` (`string`, optional)
  - `profile` (`string`, optional): Override auto-detected governance profile.
  - `dry_run` (`boolean`, optional, default `false`): Preview without writing files.
  - `use_subagents` (`boolean`, optional, default `false`): Dispatch isolated adopter subagents.
  - `runner_cmd` (`string`, optional): Allowed runner CLI binary.
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 26,
    "method": "tools/call",
    "params": {
      "name": "didsemver_adopt",
      "arguments": {"profile": "web-api", "dry_run": true}
    }
  }
  ```
- **Response Fields**: `ok`, `profile`, `short_version`, `gov_digest`, `adopted_features`, `legacy_debt_count`, `receipts_count`.

### 26. `didsemver_dispatch_subagent`

Dispatch isolated ephemeral subagent(s) with watchdog circuit breaker and Ed25519 receipts.

- **Required**: *none*
- **Parameters**:
  - `root` (`string`, optional)
  - `feature` (`string`, optional, aliases: `feature_name`, `name`): Target feature; if omitted, dispatches across all active features.
  - `role` (`string`, optional, alias: `agent_role`, default `"feature-implementer"`): Canonical roles are `feature-implementer`, `verifier`, `security-auditor`.
    - **Role Aliases**: `"feature-worker"`, `"worker"`, `"implementer"` -> `"feature-implementer"`; `"auditor"`, `"security"` -> `"security-auditor"`; `"verify"` -> `"verifier"`.
  - `runner_cmd` (`string`, optional): Allowed runner CLI binary.
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 27,
    "method": "tools/call",
    "params": {
      "name": "didsemver_dispatch_subagent",
      "arguments": {"feature": "BILLING", "role": "auditor"}
    }
  }
  ```
- **Response Fields**: `receipts` (list of signed `SubagentReceipt` objects).

### 27. `didsemver_promote_pipeline`

Run progressive stage-gate compilation from the current stage up to `target_stage` (`0x01-PRT`..`0x05-PRD`), optionally checking tasks and dispatching the 3-role consensus swarm before `0x04-RCD`.

- **Required**: *none*
- **Parameters**:
  - `root` (`string`, optional)
  - `target_stage` (`string`, optional, alias: `stage`, default `"0x03-BET"`)
  - `check_tasks` (`boolean`, optional, default `false`): Mark active feature tasks `[x]` before running pipeline.
  - `dispatch_consensus` (`boolean`, optional, default `false`): Dispatch all 3 consensus roles before `0x04-RCD`.
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 28,
    "method": "tools/call",
    "params": {
      "name": "didsemver_promote_pipeline",
      "arguments": {"target_stage": "0x03-BET", "check_tasks": true}
    }
  }
  ```
- **Response Fields**: `ok`, `reached_stage` (or `stopped_at` when blocked), `steps` (list of `{stage, passed, short_version, violations}`).

### 28. `didsemver_capture_memory`

Capture a secret-scrubbed memory snapshot and refresh `.agent-gov/LEAN_INDEX.md`.

- **Required**: `scope`, `summary`
- **Parameters**:
  - `root` (`string`, optional)
  - `scope` (`string`, required): Memory scope label (e.g., `"architecture"`).
  - `summary` (`string`, required): Concise memory summary.
  - `payload` (`object`, optional): Structured metadata (scrubbed against `security.secret_patterns`).
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 29,
    "method": "tools/call",
    "params": {
      "name": "didsemver_capture_memory",
      "arguments": {"scope": "auth", "summary": "Switched JWT signing to Ed25519"}
    }
  }
  ```
- **Response Fields**: Memory snapshot metadata (`ok`, `path`, `scope`, `summary`, `semver`).

### 29. `didsemver_telemetry_tail`

Read recent `TELEMETRY_LEDGER.jsonl` events.

- **Required**: *none*
- **Parameters**:
  - `root` (`string`, optional)
  - `limit` (`integer`, optional, default `20`): Maximum number of recent events to return.
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 30,
    "method": "tools/call",
    "params": {"name": "didsemver_telemetry_tail", "arguments": {"limit": 10}}
  }
  ```
- **Response Fields**: `events` (list of telemetry event objects).

### 30. `didsemver_hook_gate`

Evaluate an official CLI or Git hook against anti-tamper, file-lease, Conventional Commit, secret, and K2 invariant gates.

- **Required**: `hook_name` (or alias `event` / `hook`)
- **Parameters**:
  - `root` (`string`, optional)
  - `hook_name` (`string`, aliases: `event`, `hook`): Hook name (e.g., `"PreToolUse"`, `"GitCommitMsg"`, `"Stop"`).
  - `cli` (`string`, optional): Host CLI format hint.
  - `payload` (`object`, optional): Hook event payload (`tool_input`, `file_path`, `command`, `content`, `message`, `session_id`, etc.).
- **Example Payload**:
  ```json
  {
    "jsonrpc": "2.0",
    "id": 31,
    "method": "tools/call",
    "params": {
      "name": "didsemver_hook_gate",
      "arguments": {
        "hook_name": "PreToolUse",
        "payload": {"file_path": ".agent-gov/MANIFEST.lock"}
      }
    }
  }
  ```
- **Response Fields**: `allowed` (`bool`), `hook` (`string`), `reason` (`string`).
