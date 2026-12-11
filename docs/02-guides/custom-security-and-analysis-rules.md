---
title: Custom Security & Analysis Rules
description: Customize TODO/stub markers, secret scanning/scrubbing regexes, dangerous bash patterns, non-source extensions, test detection, and verify.cmd inline flags via .agent-gov/config.yaml without editing source code.
status: stable
owner: "@didsemver/core-engineers"
last_reviewed: 2026-12-11
tags: [guides, security, analysis, configuration, ast]
hide:
  - footer
---

# Custom Security & Analysis Rules

Every team has domain-specific markers, internal token formats, custom file extensions, and organization-wide shell policies. **DID-SemVer** (`v0.1.0`) exposes its entire security and static-analysis rule engine through `.agent-gov/config.yaml` (`GovConfig`), allowing you to extend or replace defaults **without modifying DID-SemVer's source code**.

---

## 1. Customizing `TODO`, `FIXME`, and Stub Markers (`analysis`)

At stage `0x01-PRT`, the AST/Lexer analyzer blocks `IMPL_MARKER` (`TODO`, `FIXME`, `XXX`, `HACK`) and `IMPL_STUB` (`todo!`, `unimplemented!`, `NotImplementedError`).

Use `extra_todo_markers` and `extra_stub_markers` to **append** organization-specific markers while keeping all defaults, or override `todo_markers` / `stub_markers` to **replace** the list completely:

```yaml
analysis:
  # Append custom markers to the built-in defaults (TODO, FIXME, XXX, HACK)
  extra_todo_markers:
    - TEMP
    - WORKAROUND
    - REVIEW_ME

  # Append custom stub markers to (todo!, unimplemented!, NotImplementedError)
  extra_stub_markers:
    - raise NotImplemented
    - panic!("not implemented")
```

*(Note: Decorators listed in `exempt_stub_decorators`—default `["abstractmethod", "overload"]`—are exempt from stub detection in Python abstract interfaces.)*

---

## 2. Custom API Key & Secret Regexes (`security.extra_secret_patterns`)

DID-SemVer's secret engine (`scan_secrets` and `scrub_secrets`) uses `SecretPatternRule` entries with four fields:

- `name`: Human-readable label shown in `SECRET_LEAK` / `INV_SECRET` violations.
- `pattern`: Python regular expression.
- `scan` (`bool`, default `true`): Whether `0x02-ALP` and `pre-commit` / `PreToolUse` hooks flag matches as `SECRET_LEAK`.
- `scrub` (`bool`, default `true`): Whether `didsemver_capture_memory` and ledger telemetry redact matches before writing to disk.

Built-in `secret_patterns` already cover AWS Access Keys (`AKIA...`), OpenAI/Stripe keys (`sk_live_...`, `rk_test_...`), GitHub tokens (`ghp_...`, `gho_...`, etc.), Private Key blocks, Google API keys (`AIza...`), Slack tokens (`xox...`), Bearer/Basic auth headers, URL credentials, and generic credential assignments.

Add your company's internal token prefixes via `security.extra_secret_patterns`:

```yaml
security:
  extra_secret_patterns:
    - name: Internal Acme Service Token
      pattern: '\bacme_(?:prod|stg)_[A-Za-z0-9]{24,}\b'
      scan: true
      scrub: true
    - name: Internal Webhook Signing Secret
      pattern: '\bwhsec_[A-Za-z0-9]{32,}\b'
      scan: true
      scrub: true
```

---

## 3. Dangerous Bash Patterns & Inline Verification Flags (`security`)

### Customizing `dangerous_bash_patterns`

The hook gatekeeper (`didsemver hook PreToolUse` / `BeforeTool`) inspects shell commands against `security.dangerous_bash_patterns` (which block `rm -rf`, `git push --force`, `git commit --no-verify`, `curl | sh`, and direct shell mutations of `.agent-gov/` trust files) plus `security.extra_dangerous_bash_patterns`:

```yaml
security:
  extra_dangerous_bash_patterns:
    - pattern: '\bterraform\s+destroy\b'
      description: Destructive Terraform teardown blocked by governance hook
    - pattern: '\bkubectl\s+delete\s+namespace\b'
      description: Namespace deletion requires manual operator approval
```

### Inline Verification Flags & Allowed `verify.cmd` Binaries

At stage `0x03-BET`, `verify.cmd` must start with a binary listed in top-level `allow_verify_cmds` and cannot contain shell metacharacters or flags in `security.disallowed_inline_flags` (default `["-c", "-e", "--eval"]` for `python`, `python3`, `node`, `npx`).

To permit a custom test runner binary (e.g., `poetry` or `uv`) or tighten disallowed flags:

```yaml
allow_verify_cmds:
  - pytest
  - python3
  - ruff
  - mypy
  - uv
  - cargo
  - go

security:
  disallowed_inline_flags:
    - "-c"
    - "-e"
    - "--eval"
    - "--exec"
```

---

## 4. Non-Source Extensions & Binary Sniffing (`analysis`)

During `didsemver adopt`, `iter_source_files`, and `0x02-ALP` secret scanning, DID-SemVer skips binary files (sniffing `analysis.binary_sniff_bytes`, default `4096`), `ignore_dirs`, files larger than `max_file_bytes` (default `512000`), and extensions in `analysis.non_source_exts` + `analysis.extra_non_source_exts`.

Add project-specific asset or generated extensions without touching code:

```yaml
max_file_bytes: 512000

ignore_dirs:
  - .git
  - .agent-gov
  - __pycache__
  - node_modules
  - .venv
  - dist
  - build
  - .next

analysis:
  extra_non_source_exts:
    - .snap
    - .tfstate
    - .pb.go
  non_code_lexer_names:
    - text only
    - json
    - json-ld
    - yaml
    - toml
    - ini
    - markdown
    - restructuredtext
    - xml
    - properties
    - csv
    - diff
    - bbcode
```

---

## 5. Test File Detection & Skipped-Test Rules (`analysis`)

DID-SemVer uses `analysis` settings to classify test files during `didsemver adopt` and to enforce `TEST_NO_ASSERTIONS` / `TEST_SKIPPED` at `0x02-ALP`:

```yaml
analysis:
  source_dir_hints:
    - src
    - lib
    - app
    - services
    - tests
  test_dirs:
    - tests
    - test
    - __tests__
    - spec
    - specs
    - e2e
    - integration
    - features
  test_substrings:
    - "test_"
    - "_test."
    - ".test."
    - ".spec."
    - "_spec."
  test_camel_suffixes:
    - Test
    - Tests
    - Spec
    - Specs
  skip_root_files:
    - setup.py
    - conftest.py
    - manage.py
  skip_test_decorators:
    - skip
    - xfail
  skip_test_calls:
    - pytest.skip
    - pytest.xfail
    - self.skipTest
    - it.skip
    - test.skip
    - describe.skip
    - xit
    - xtest
    - t.Skip
```

After updating `.agent-gov/config.yaml`, run `didsemver validate --stage 0x02-ALP --strict` to verify your custom rules immediately against the repository.

---

## Related Guides

- [Configuration & Profiles Reference](../03-reference/configuration.md)
- [CI/CD Quality Gates](ci-cd-gates.md)
- [Brownfield Adoption Tutorial](../01-tutorials/02-brownfield-adoption.md)
