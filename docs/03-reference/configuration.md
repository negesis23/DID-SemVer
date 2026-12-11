---
title: Configuration & Profiles
description: Complete schema reference for .agent-gov/config.yaml (GovConfig), all nested configuration sections, default values, and built-in governance profiles.
status: stable
owner: "@didsemver/core-engineers"
last_reviewed: 2026-12-10
tags: [reference, configuration, profiles]
hide:
  - footer
---

# Configuration & Governance Profiles

DID-SemVer v0.1.0 is configured through `.agent-gov/config.yaml`, validated at runtime against the Pydantic `GovConfig` model (`didsemver.adapters.config.gov_config`). All models use `ConfigDict(extra="ignore")`, so unknown keys are silently ignored and omitted fields fall back to their documented defaults.

---

## Top-Level `GovConfig` Schema

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `profile` | `str` | `"generic"` | Active governance profile (`cli`, `embedded`, `frontend`, `fullstack`, `game`, `generic`, `ml-ai`, `systems`, `web-api`). Determines required per-feature contract files and extra invariants. |
| `ignore_dirs` | `List[str]` | `[".git", ".agent-gov", "__pycache__", "node_modules", ".venv", "venv", "target", "dist", "build"]` | Directory names excluded during source AST discovery, file scanning, and Merkle tree hashing. |
| `max_file_bytes` | `int` | `512000` | Maximum file size in bytes (500 KiB) allowed for bound implementation/test files before triggering `FILE_TOO_LARGE`. |
| `allow_verify_cmds` | `List[str]` | See below | Allowlisted executable base names permitted in `verify.cmd` during `0x03-BET` gate evaluation. |
| `protected_gov_paths` | `List[str]` | See below | Signed/critical `.agent-gov/` paths protected from direct agent edits by the `PreToolUse` anti-tamper hook gate. |
| `security` | `SecurityConfig` | `{}` (defaults) | Secret scanning/scrubbing rules, dangerous bash patterns, and disallowed inline execution flags. |
| `swarm` | `SwarmConfig` | `{}` (defaults) | Subagent orchestrator timeouts, file lease TTLs, watchdog thresholds, output truncation, and allowed runner binaries. |
| `analysis` | `AnalysisConfig` | `{}` (defaults) | AST/Lexer analysis thresholds, stub/TODO markers, test skip/exempt decorators, and source/test classification heuristics. |
| `git` | `GitConfig` | `{}` (defaults) | Sovereign Git timeouts, log/changelog limits, commit header length, and Conventional Commit types. |
| `telemetry` | `TelemetryConfig` | `{}` (defaults) | Telemetry ledger tailing, memory listing, preview truncation, and slug limits. |
| `narrator` | `NarratorConfig` | `{}` (defaults) | Human-readable version narrator defaults, lexicon override path, and inline custom lexicon overrides. |

### Default `allow_verify_cmds`

```yaml
allow_verify_cmds:
  - pytest
  - python3
  - python
  - node
  - tsx
  - ts-node
  - vitest
  - jest
  - mocha
  - npm
  - npx
  - yarn
  - pnpm
  - bun
  - deno
  - go
  - cargo
  - make
  - just
  - zig
  - mix
  - dart
  - flutter
  - bundle
  - rspec
  - mvn
  - gradle
  - gradlew
  - ctest
  - swift
  - phpunit
  - dotnet
  - ruff
  - mypy
  - eslint
  - tsc
```

### Default `protected_gov_paths`

```yaml
protected_gov_paths:
  - .agent-gov/MANIFEST.lock
  - .agent-gov/LEDGER.jsonl
  - .agent-gov/trust/
  - .agent-gov/SUBAGENT_RECEIPTS/
  - .agent-gov/.keys/
  - .agent-gov/FILE_LEASES.json
  - .agent-gov/WATCHDOG_STATE.json
```

---

## `security` (`SecurityConfig`)

Controls secret detection/redaction, dangerous shell command vetoes, and inline code-execution flags in `verify.cmd`.

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `secret_patterns` | `List[SecretPatternRule]` | 11 built-in rules (see below) | Primary secret regex rules used for AST/hook scanning and memory/log scrubbing. |
| `extra_secret_patterns` | `List[SecretPatternRule]` | `[]` | Additional project-specific secret rules appended to `secret_patterns` without replacing defaults. |
| `dangerous_bash_patterns` | `List[BashPatternRule]` | 5 built-in rules (see below) | Regex rules vetoed by the `PreToolUse` hook when evaluating shell commands. |
| `extra_dangerous_bash_patterns` | `List[BashPatternRule]` | `[]` | Additional project-specific bash veto rules appended to `dangerous_bash_patterns`. |
| `disallowed_inline_flags` | `List[str]` | `["-c", "-e", "--eval"]` | CLI flags rejected in `verify.cmd` (triggers `VERIFY_CMD_DISALLOWED`) to prevent arbitrary inline code execution. |

### `SecretPatternRule`

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `name` | `str` | *required* | Human-readable rule label emitted in `SECRET_LEAK` / `INV_SECRET` messages. |
| `pattern` | `str` | *required* | Regular expression matched against source code, hook buffers, and telemetry payloads. |
| `scan` | `bool` | `true` | Whether this rule is active during source/hook secret scanning. |
| `scrub` | `bool` | `true` | Whether matches are redacted when scrubbing subagent memories and telemetry. |

#### Built-in `secret_patterns` Defaults

| `name` | `pattern` | `scan` | `scrub` |
| :--- | :--- | :--- | :--- |
| `AWS Access Key` | `AKIA[0-9A-Z]{16}` | `true` | `true` |
| `OpenAI/Stripe Secret Key` | `\b(?:sk|rk)_(?:live|test)_[A-Za-z0-9]{16,}\b` | `true` | `true` |
| `GitHub Token` | `\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b` | `true` | `true` |
| `Private Key Block` | `-----BEGIN (?:RSA \|EC \|OPENSSH \|PGP )?PRIVATE KEY-----` | `true` | `false` |
| `Google API Key` | `\bAIza[0-9A-Za-z_-]{35}\b` | `true` | `true` |
| `Slack Token` | `\bxox[baprs]-[A-Za-z0-9-]{10,}\b` | `true` | `true` |
| `Bearer Token` | `Bearer\s+[A-Za-z0-9\-._~+/]+=*` | `false` | `true` |
| `Basic Auth` | `Basic\s+[A-Za-z0-9+/=]{8,}` | `false` | `true` |
| `Private Key Full Block` | `-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z0-9 ]*PRIVATE KEY-----` | `false` | `true` |
| `URL Credentials` | `[a-zA-Z][a-zA-Z0-9+.-]*://[^\s:@/]+:[^\s@/]+@` | `false` | `true` |
| `Generic Credential Assignment` | `(?i)(?:password\|passwd\|api_key\|apikey\|secret_key\|access_token\|private_key)\s*[=:]\s*['"]?[^\s'"]{6,}` | `false` | `true` |

### `BashPatternRule`

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `pattern` | `str` | *required* | Regular expression matched against bash commands in `PreToolUse`. |
| `description` | `str` | *required* | Human-readable veto explanation returned on exit code `2`. |

#### Built-in `dangerous_bash_patterns` Defaults

1. **Destructive recursive force delete (`rm -rf`)**: `(?:^|[\s;|&/])rm\s+(?:-[a-zA-Z]*r[a-zA-Z]*f|-[a-zA-Z]*f[a-zA-Z]*r|-r\s+-f|-f\s+-r|--recursive\s+--force|--force\s+--recursive)\b`
2. **Force push (`git push --force` / `-f`)**: `\bgit\b.*\bpush\b.*(?:--force(?:-with-lease)?|\s-f\b)`
3. **Hook bypass (`git commit --no-verify` / `core.hooksPath`)**: `\bgit\b.*(?:\bcommit\b.*(?:--no-verify|\s-n\b)|-c\s+core\.hooksPath=)`
4. **Unverified remote pipe/process execution**: `(?:\b(?:curl|wget)\b.*\|\s*(?:sh|bash|zsh|dash|python3?|node)|\b(?:sh|bash|zsh|dash|python3?)\s+<\(\s*(?:curl|wget)\b)`
5. **Direct shell mutation of signed governance trust files**: `(?:MANIFEST\.lock|LEDGER\.jsonl|FILE_LEASES\.json|WATCHDOG_STATE\.json|SUBAGENT_RECEIPTS|\.agent-gov/(?:trust|\.keys)|\.agent-gov/\*)`

---

## `swarm` (`SwarmConfig`)

Controls isolated subagent execution, multi-session file leases, and the Watchdog circuit breaker.

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `timeout_s` | `int` | `180` | Execution timeout in seconds for a single isolated subagent invocation. |
| `lease_ttl_s` | `int` | `300` | Default time-to-live in seconds for multi-session file leases in `FILE_LEASES.json`. |
| `watchdog_max_failures` | `int` | `3` | Consecutive subagent failures before the Watchdog circuit breaker trips open for that `(feature, role)`. |
| `summary_max_chars` | `int` | `400` | Maximum characters retained in subagent receipt `output_summary`. |
| `log_preview_chars` | `int` | `120` | Maximum characters logged for command previews in `TELEMETRY_LEDGER.jsonl`. |
| `console_max_chars` | `int` | `220` | Maximum characters printed to console for subagent output previews. |
| `capsule_max_prompt_chars` | `int` | `6000` | Maximum character budget for an isolated subagent prompt capsule. |
| `max_workers` | `int` | `4` | Maximum concurrent worker processes/threads for swarm dispatch. |
| `allowed_runners` | `List[str]` | `["claude", "agy", "codex", "cursor-agent"]` | Allowlisted external AI CLI binaries accepted by `--runner` / `runner_cmd`. |

---

## `analysis` (`AnalysisConfig`)

Controls universal AST/Lexer analysis, verification execution limits, stub/TODO detection, and file classification.

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `binary_sniff_bytes` | `int` | `4096` | Number of leading bytes inspected to classify a file as binary. |
| `verify_default_timeout_s` | `int` | `60` | Default timeout in seconds when executing `verify.cmd` in `0x03-BET`. |
| `verify_output_max_chars` | `int` | `160` | Maximum stderr/stdout characters included in `VERIFY_FAILED` violation messages. |
| `max_debt_items` | `int` | `100` | Maximum legacy debt findings recorded during `didsemver adopt`. |
| `todo_markers` | `List[str]` | `["TODO", "FIXME", "XXX", "HACK"]` | Comment markers flagged as `IMPL_MARKER`. |
| `extra_todo_markers` | `List[str]` | `[]` | Additional comment markers appended to `todo_markers`. |
| `stub_markers` | `List[str]` | `["todo!", "unimplemented!", "NotImplementedError"]` | Unimplemented stub tokens/exceptions flagged as `IMPL_STUB`. |
| `extra_stub_markers` | `List[str]` | `[]` | Additional stub markers appended to `stub_markers`. |
| `skip_test_decorators` | `List[str]` | `["skip", "xfail"]` | Python decorator names flagged as `TEST_SKIPPED`. |
| `exempt_stub_decorators` | `List[str]` | `["abstractmethod", "overload"]` | Python decorators exempted from empty-body `IMPL_STUB` checks. |
| `skip_test_calls` | `List[str]` | `["pytest.skip", "pytest.xfail", "self.skipTest", "it.skip", "test.skip", "describe.skip", "xit", "xtest", "t.Skip"]` | Test-skipping function calls flagged as `TEST_SKIPPED`. |
| `non_source_exts` | `List[str]` | 58 extensions (images, audio/video, archives, docs, fonts, binaries, `.lock`, `.md`, `.json`, `.yaml`, `.csv`, `.log`, etc.) | File extensions skipped by source code AST/lexer analysis. |
| `extra_non_source_exts` | `List[str]` | `[]` | Additional extensions appended to `non_source_exts`. |
| `non_code_lexer_names` | `List[str]` | `["text only", "json", "json-ld", "yaml", "toml", "ini", "markdown", "restructuredtext", "xml", "properties", "csv", "diff", "bbcode"]` | Pygments lexer names treated as non-code data/documentation files. |
| `source_dir_hints` | `List[str]` | `["src", "lib", "app", "pkg", "internal", "cmd", "crates", "packages", "services", "modules", "core", "domain", "api", "workers", "handlers", "tests", "test", "__tests__", "spec", "specs", "e2e", "integration", "features"]` | Directory names used during brownfield adoption to discover source and test roots. |
| `test_dirs` | `List[str]` | `["tests", "test", "__tests__", "spec", "specs", "e2e", "integration", "features"]` | Directory names classifying contained files as test files. |
| `test_substrings` | `List[str]` | `["test_", "_test.", ".test.", ".spec.", "_spec."]` | Filename substrings classifying a file as a test file. |
| `test_camel_suffixes` | `List[str]` | `["Test", "Tests", "Spec", "Specs"]` | Filename stem suffixes classifying a file as a test file (e.g., `UserServiceTest.java`). |
| `skip_root_files` | `List[str]` | `["setup.py", "conftest.py", "manage.py"]` | Root-level files excluded from brownfield domain inference. |

---

## `git` (`GitConfig`)

Controls Sovereign Git operations, changelog generation, and Conventional Commit validation.

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `command_timeout_s` | `int` | `20` | Subprocess timeout in seconds for underlying `git` CLI invocations. |
| `log_limit` | `int` | `15` | Default commit count returned by `didsemver git log`. |
| `changelog_max_commits` | `int` | `50` | Maximum commits scanned per release section when generating `CHANGELOG.md`. |
| `changelog_max_releases` | `int` | `25` | Maximum historical releases rendered in `CHANGELOG.md`. |
| `commit_header_max_chars` | `int` | `100` | Maximum character length allowed for Conventional Commit header lines. |
| `conventional_types` | `List[str]` | `["feat", "fix", "sec", "perf", "refactor", "test", "docs", "build", "ci", "chore", "revert", "style", "release"]` | Valid Conventional Commit type prefixes enforced by `GitCommitMsg` and `didsemver git commit`. |
| `extra_conventional_types` | `List[str]` | `[]` | Additional custom commit types appended to `conventional_types`. |

---

## `telemetry` (`TelemetryConfig`)

Controls telemetry ledger reading, memory snapshots, and documentation preview formatting.

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `tail_limit` | `int` | `20` | Default number of events returned by `didsemver telemetry` and `didsemver_telemetry_tail`. |
| `memory_list_limit` | `int` | `15` | Default number of memory entries returned by `didsemver memory`. |
| `doc_preview_chars` | `int` | `100` | Maximum character length for rule/doc previews in generated documentation. |
| `doc_constraint_chars` | `int` | `80` | Maximum character length for constraint summaries in generated documentation. |
| `slug_max_chars` | `int` | `48` | Maximum character length for generated file slugs (RFC, SOP, ADR, memory snapshots). |

---

## `narrator` (`NarratorConfig`)

Controls the deterministic human-readable version narrator (`didsemver_narrate`, `human_summary`, and `human_narrative`). See [Lexicon Schema Reference](lexicon-schema.md) for full details.

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `default_lang` | `str` | `"en"` | Default output language (`"en"` or `"id"`, or any custom top-level language key in the lexicon). |
| `default_mode` | `str` | `"narrative"` | Default narration mode (`"concise"` or `"narrative"`) when `mode` is not explicitly specified. |
| `max_inline_items` | `int` | `2` | Maximum K3 specifications or K2 invariants listed inline before collapsing the remainder (e.g., `and 2 additional specifications`). Minimum clamped to `1`. |
| `include_rule_ids` | `bool` | `true` | Whether to append `(RULE-ID)` after rule titles in narrated prose. |
| `lexicon_override_path` | `str` | `".agent-gov/lexicon.yaml"` | Path (relative to project root, or absolute) to a YAML file deep-merged over the built-in lexicon. |
| `custom_lexicon` | `Dict[str, Any]` | `{}` | Inline lexicon overrides deep-merged after `lexicon_override_path`. |

---

## Complete Example `.agent-gov/config.yaml`

```yaml
profile: web-api
max_file_bytes: 1048576

ignore_dirs:
  - .git
  - .agent-gov
  - __pycache__
  - node_modules
  - .venv
  - dist
  - build

allow_verify_cmds:
  - pytest
  - ruff
  - mypy
  - npm
  - go
  - cargo

security:
  disallowed_inline_flags:
    - "-c"
    - "-e"
    - "--eval"
  extra_secret_patterns:
    - name: Internal Service Token
      pattern: 'ist_live_[A-Za-z0-9]{24,}'
      scan: true
      scrub: true
  extra_dangerous_bash_patterns:
    - pattern: '\bterraform\s+destroy\b'
      description: Direct terraform destroy is forbidden in agent sessions

swarm:
  timeout_s: 240
  lease_ttl_s: 600
  watchdog_max_failures: 3
  max_workers: 4
  allowed_runners:
    - claude
    - codex
    - cursor-agent

analysis:
  verify_default_timeout_s: 90
  max_debt_items: 150
  extra_todo_markers:
    - TEMP
    - REVIEW
  extra_non_source_exts:
    - .parquet
    - .onnx

git:
  command_timeout_s: 30
  log_limit: 20
  changelog_max_commits: 100
  commit_header_max_chars: 100
  extra_conventional_types:
    - deps

telemetry:
  tail_limit: 30
  memory_list_limit: 20
  slug_max_chars: 48

narrator:
  default_lang: en
  default_mode: narrative
  max_inline_items: 3
  include_rule_ids: true
  lexicon_override_path: .agent-gov/lexicon.yaml
  custom_lexicon:
    en:
      phrases:
        provenance_prefix: "Engineered"
```

---

## Built-in Governance Profiles

Selecting a `profile` in `.agent-gov/config.yaml` (or via `didsemver init --profile <name>` / `didsemver adopt --profile <name>`) enforces profile-specific contract files inside every `FEAT_*` directory and scaffolds extra K2 architectural invariants in `.agent-gov/02_ARCH_INVARIANTS/`.

| Profile | Contract File | Required Files per Feature | Extra Invariants |
| :--- | :--- | :--- | :--- |
| `cli` | `CLI_CONTRACT.md` | `SPECS.md`, `CLI_CONTRACT.md`, `EDGE_CASES.md`, `VERIFICATION_MATRIX.md` | - |
| `embedded` | `HARDWARE_CONTRACT.md` | `SPECS.md`, `HARDWARE_CONTRACT.md`, `TIMING_BUDGET.md`, `VERIFICATION_MATRIX.md` | - |
| `frontend` | `DESIGN.md` | `SPECS.md`, `DESIGN.md`, `TASKS.md`, `EDGE_CASES.md`, `VERIFICATION_MATRIX.md` | `INV_DESIGN_TOKENS.md` |
| `fullstack` | `API_CONTRACT.md` | `SPECS.md`, `API_CONTRACT.md`, `DESIGN.md`, `TASKS.md`, `EDGE_CASES.md`, `VERIFICATION_MATRIX.md` | `SEC_ZERO_TRUST.md`, `INV_DESIGN_TOKENS.md` |
| `game` | `STATE_MACHINE.md` | `SPECS.md`, `STATE_MACHINE.md`, `TICK_BUDGET.md`, `VERIFICATION_MATRIX.md` | - |
| `generic` | `CONTRACT.md` | `SPECS.md`, `CONTRACT.md`, `EDGE_CASES.md`, `VERIFICATION_MATRIX.md` | - |
| `ml-ai` | `DATA_CONTRACT.md` | `SPECS.md`, `DATA_CONTRACT.md`, `EVAL_MATRIX.md`, `EDGE_CASES.md` | - |
| `systems` | `CONTRACT.md` | `SPECS.md`, `CONTRACT.md`, `EDGE_CASES.md`, `VERIFICATION_MATRIX.md` | - |
| `web-api` | `API_CONTRACT.md` | `SPECS.md`, `API_CONTRACT.md`, `EDGE_CASES.md`, `VERIFICATION_MATRIX.md` | `SEC_ZERO_TRUST.md`, `NET_RESILIENCE.md` |
