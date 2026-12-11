---
title: Exit Codes & Gatekeeper Catalog
description: Complete reference for CLI and hook POSIX exit codes, PreToolUse veto behavior, domain exceptions, and all governance violation codes.
status: stable
owner: "@didsemver/core-engineers"
last_reviewed: 2026-12-10
tags: [reference, errors, gates, hooks]
hide:
  - footer
---

# Exit Codes & Gatekeeper Violation Catalog

## POSIX Exit Codes

| Exit Code | Context | Meaning |
| :--- | :--- | :--- |
| `0` | All CLI commands & hooks | Operation succeeded, validation/gatekeeper passed, or hook allowed the action. |
| `1` | CLI commands | General runtime error, unhandled `DidSemVerError`, missing required CLI arguments (e.g., `lease acquire` without `--file`), failed `verify`/`doctor`/`resolve`/`promote`/`demote`/`dispatch`/`swarm`/`git`, or `validate`/`status`/`compile` invoked with `--strict` when BLOCKER violations exist. |
| `2` | `didsemver hook` | **Hook Gatekeeper active veto.** The evaluated hook (`PreToolUse`, `BeforeTool`, `GitCommitMsg`, `Stop`, `SubagentStop`, `AfterAgent`) blocked the operation. The formatted host-CLI JSON response is written to `stdout` and the veto reason is written to `stderr`. |
| `130` | All CLI commands | Process interrupted by `SIGINT` (`Ctrl+C`) or `SIGTERM` via `_install_signal_handlers`. |

---

## Hook Exit Code `2` (`PreToolUse` & Gatekeeper Vetoes)

When `didsemver hook <hook_name>` returns exit code `2`, the host AI CLI or Git hook **must abort** the pending action. In `PreToolUse` / `BeforeTool`, gates are evaluated in the following order:

1. **Malformed Hook Payload**: Payload fails `HOOK_PAYLOAD_SCHEMA` validation.
2. **Anti-Tamper Protection (`HOOK_VETO_TAMPER`)**: Target file matches `protected_gov_paths` (e.g., `.agent-gov/MANIFEST.lock`, `LEDGER.jsonl`, `trust/`, `.keys/`, `FILE_LEASES.json`, `WATCHDOG_STATE.json`, `SUBAGENT_RECEIPTS/`).
3. **Dangerous Bash Command (`HOOK_VETO_BASH`)**: Shell command matches `security.dangerous_bash_patterns` or `security.extra_dangerous_bash_patterns` (e.g., `rm -rf`, `git push --force`, `git commit --no-verify`, `curl | sh`, shell edits to signed trust files).
4. **Git Commit / Push Governance Gate (`HOOK_VETO_COMMIT_MSG`, `HOOK_VETO_GIT_GOV`, `HOOK_VETO_GIT_PUSH`)**:
   - `git commit -m "..."` with an invalid Conventional Commit header is vetoed.
   - `git commit` or `git push` in a governed repo (`.agent-gov/` present) runs `validate_governance()` and vetoes if `gatekeeper_passed` is `false`.
5. **Multi-Session File Lease Conflict (`HOOK_VETO_LEASE`)**: Target file is actively leased by a different live `session_id` in `FILE_LEASES.json`.
6. **Secret Leak Detection (`HOOK_VETO_SECRET`)**: Written buffer matches any active `scan: true` rule in `security.secret_patterns` or `extra_secret_patterns`.
7. **K2 Architectural Invariant Violation**: Written buffer (after stripping comments) matches a K2 `forbid` clause (`kind: call | pattern | term`) scoped to the target file glob.

Other hooks that return exit code `2` on failure:
- `GitCommitMsg` (`HOOK_COMMIT_MSG`): Invalid Conventional Commit message.
- `Stop` / `SubagentStop` / `AfterAgent` (`HOOK_GATE_STOP`): Project fails `scan_governance()` gatekeeper checks.

---

## Domain Exceptions (`didsemver.domain.errors`)

When an unhandled exception reaches the CLI entrypoint (`didsemver.entrypoints.cli.app.main`), it emits an error payload (JSON to `stdout` when `--json` is set, or formatted `Error [<code>]: <message>` to `stderr`) and exits with `getattr(exc, "exit_code", 1)`.

| Exception | Inherits From | Description |
| :--- | :--- | :--- |
| `DidSemVerError` | `Exception` | Base exception class for all DID-SemVer domain errors. |
| `GateBlockedError` | `DidSemVerError` | Raised when a strict stage-gate evaluation fails. |
| `SecurityVeto` | `DidSemVerError` | Raised on path traversal, untrusted subagent runner binary, or disallowed verification command. |
| `SigningError` | `DidSemVerError` | Raised on missing or invalid Ed25519 signing keys, key IDs, or cryptographic signatures. |
| `SpecParseError` | `DidSemVerError` | Raised on malformed YAML frontmatter or `[RULE: ...]` governance blocks. |

---

## `Violation` Record Schema

Every gatekeeper finding is returned as a `Violation` object (`didsemver.domain.models.violation.Violation`):

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `code` | `str` | *required* | Machine-readable violation identifier (see catalog below). |
| `severity` | `Severity` | `"BLOCKER"` | `"BLOCKER"` or `"WARNING"`. Only `BLOCKER` violations fail `gatekeeper_passed`. |
| `rule_id` | `str` | `""` | Associated governance Rule ID (e.g., `CORE-01.1`, `SEC-01.1`), if applicable. |
| `source_file` | `str` | `""` | Path to the spec or source file where the violation occurred. |
| `line_no` | `int` | `1` | 1-based line number of the finding. |
| `message` | `str` | *required* | Human-readable explanation of the violation and remediation context. |
| `gate` | `str` | `"0x00-DRF"` | Stage gate that emitted the violation (`0x00-DRF` through `0x05-PRD`). |

---

## Governance & AST Violation Codes

### Spec Parsing & Topology (`0x00-DRF`)

| Violation Code | Severity | Emitted By | Cause |
| :--- | :--- | :--- | :--- |
| `SPEC_YAML_ERROR` | `BLOCKER` | `parse_governance_markdown` | Invalid YAML in file frontmatter or inside a `[RULE: ...]` fenced YAML block. |
| `SPEC_SCHEMA_INVALID` | `BLOCKER` | `parse_governance_markdown` | `[RULE: ...]` YAML block is not a mapping or fails Pydantic `RuleSpec` schema validation. |
| `SPEC_DUPLICATE_ID` | `BLOCKER` | `parse_governance_markdown` | Duplicate `rule_id` declared within the same governance Markdown file. |
| `RULE_ID_COLLISION` | `BLOCKER` | `merge_rules` | Same `rule_id` declared across multiple governance files. |
| `EARS_SYNTAX_INVALID` | `BLOCKER` | `check_drf` | `ears` requirement does not start with `WHEN ... THE SYSTEM SHALL ...`. |
| `RISK_INVALID_LEVEL` | `BLOCKER` | `check_drf` | `potential_risk.level` is not one of `LOW`, `MEDIUM`, `HIGH`, or `CRITICAL`. |
| `REF_DANGLING` | `BLOCKER` | `check_drf` | Rule `depends` references an unknown `rule_id`. |
| `REF_DEPRECATED` | `WARNING` | `check_drf` | Rule `depends` references an inactive or deprecated `rule_id`. |
| `DEP_CYCLE` | `BLOCKER` | `detect_dep_cycles` | Circular dependency detected in the rule `depends` graph. |
| `FEATURE_FILE_MISSING` | `BLOCKER` | `check_drf` | Active `FEAT_*` directory is missing a contract file required by the active `profile`. |
| `MANIFEST_TAMPERED` | `BLOCKER` | `check_drf` | `.agent-gov/MANIFEST.lock` Ed25519 signature verification failed (file was modified outside `didsemver`). |
| `LEDGER_BROKEN` | `BLOCKER` | `check_drf` | `.agent-gov/LEDGER.jsonl` hash-chain or entry signature verification failed. |

### Implementation Binding & AST Checks (`0x01-PRT`)

| Violation Code | Severity | Emitted By | Cause |
| :--- | :--- | :--- | :--- |
| `IMPL_UNBOUND` | `BLOCKER` | `check_prt` | Active rule at stage `>= 0x01-PRT` does not declare any `impl.files`. |
| `PATH_TRAVERSAL` | `BLOCKER` | `check_prt` | Bound file path escapes the project root directory. |
| `FILE_TOO_LARGE` | `BLOCKER` | `check_prt` | Bound file size exceeds `GovConfig.max_file_bytes` (default `512000` bytes). |
| `IMPL_MISSING` | `BLOCKER` | `check_prt` | Bound `impl.files` path does not exist on disk. |
| `IMPL_STUB` | `BLOCKER` | `analyze_python` / `analyze_pygments` / `analyze_gherkin` / `analyze_source_file` | Empty source file, empty function body (`pass`, `...`, `{}`), unimplemented stub marker (`NotImplementedError`, `todo!`, `unimplemented!`), or Gherkin `.feature` with 0 `Scenario:` blocks. |
| `IMPL_MARKER` | `BLOCKER` | `analyze_python` / `analyze_pygments` | Unresolved marker (`TODO`, `FIXME`, `XXX`, `HACK`, or `analysis.extra_todo_markers`) found in source comments. |
| `IMPL_SYNTAX` | `BLOCKER` | `analyze_python` / `analyze_gherkin` | Python `SyntaxError` or Gherkin `.feature` missing `Feature:` header. |
| `SYMBOL_MISSING` | `BLOCKER` | `check_prt` | Required `impl.symbols` entry not found in AST/Lexer symbol extraction across bound implementation files. |
| `NO_CODE_DELTA` | `BLOCKER` | `check_prt` | Feature's `source_merkle` is identical to `baseline_source_merkle` recorded at `add-feature` time (no implementation code written yet). |

### Security, Invariants & Test Quality (`0x02-ALP`)

| Violation Code | Severity | Emitted By | Cause |
| :--- | :--- | :--- | :--- |
| `SECRET_LEAK` | `BLOCKER` | `scan_secrets` (surfaced in `check_alp` / `check_prt`) | Hardcoded secret matching `security.secret_patterns` or `extra_secret_patterns` detected in bound source or test files. |
| `INV_SECRET` | `BLOCKER` | `check_alp` | K2 invariant secret scan (`scan_secrets`) matched in files covered by a K2 rule. |
| `TEST_SKIPPED` | `BLOCKER` | `check_alp` / `analyze_python` / `analyze_pygments` | Skipped test decorator (`@pytest.mark.skip`, `@unittest.skip`, `xfail`) or skip call (`pytest.skip`, `it.skip`, `t.Skip`, etc.) detected. |
| `TEST_TAUTOLOGY` | `BLOCKER` | `analyze_python` | Tautological assertion detected in a bound test file (e.g., `assert True`, `assert x == x`). |
| `TEST_NO_ASSERTIONS` | `BLOCKER` | `check_alp` | Bound test file has `0` real assertions. |
| `REGEX_INVALID` | `BLOCKER` | `check_alp` | A K2 invariant `forbid` clause contains an invalid regular expression. |
| `INV_FORBID` | `BLOCKER` | `check_alp` | Source file matched a K2 architectural invariant `forbid` clause (`call`, `pattern`, or `term`). |
| `INV_REQUIRE` | `BLOCKER` | `check_alp` | Source file failed a K2 architectural invariant `require` clause. |
| `RISK_UNMITIGATED` | `BLOCKER` | `check_alp` | Rule declares a `HIGH` or `CRITICAL` `potential_risk` without an explicit `mitigation` or `verification`. |

### Verification Execution (`0x03-BET`)

| Violation Code | Severity | Emitted By | Cause |
| :--- | :--- | :--- | :--- |
| `VERIFY_CMD_MISSING` | `BLOCKER` | `check_bet` | Stage `>= 0x03-BET` requires `verify.cmd` on every active K3 rule. |
| `VERIFY_CMD_DISALLOWED` | `BLOCKER` | `check_bet` | `verify.cmd` contains shell metacharacters, cannot be parsed, uses a binary not in `allow_verify_cmds`, or passes a flag in `security.disallowed_inline_flags` (`-c`, `-e`, `--eval`). |
| `VERIFY_FAILED` | `BLOCKER` | `check_bet` | `verify.cmd` exited non-zero, timed out, or failed to execute. |

### Release Candidate Consensus (`0x04-RCD`)

| Violation Code | Severity | Emitted By | Cause |
| :--- | :--- | :--- | :--- |
| `CHECKBOX_INCOMPLETE` | `BLOCKER` | `check_rcd` | Rule has unchecked `- [ ]` task checkboxes (`checkboxes_done < checkboxes_total`). |
| `CONSENSUS_MISSING` | `BLOCKER` | `check_rcd` | Active feature lacks `3/3` Ed25519-signed `COMPLETED` subagent receipts (`feature-implementer`, `verifier`, `security-auditor`). |

### Production Seal (`0x05-PRD`)

| Violation Code | Severity | Emitted By | Cause |
| :--- | :--- | :--- | :--- |
| `MANIFEST_REQUIRED` | `BLOCKER` | `check_prd` | `0x05-PRD` requires an existing, valid Ed25519-signed `.agent-gov/MANIFEST.lock`. |
| `LEDGER_EMPTY` | `BLOCKER` | `check_prd` | `0x05-PRD` requires a non-empty, hash-chained `.agent-gov/LEDGER.jsonl`. |
