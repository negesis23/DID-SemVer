---
title: Universal AST & Configurable Gates
description: Deep dive into Python AST + tokenize analysis, Pygments 500+ language lexing, Gherkin BDD parsing, comment-immunity, secret scanning/scrubbing, and configurable rule evaluation.
status: stable
owner: "@didsemver/core-engineers"
last_reviewed: 2026-12-11
tags: [explanation, ast, security, analysis]
hide:
  - footer
---

# Universal AST & Configurable Gates

`didsemver` verifies code quality, symbol bindings, and security invariants without locking projects into a single programming language. `analyze_source_file()` (`src/didsemver/adapters/analysis/ast_analyzer/analyze_source_file.py`) dispatches each file through a three-tier analysis pipeline and feeds the resulting `CodeAuditResult` into the Stage-Gate engine.

```mermaid
flowchart TD
    F["Source File"] --> E{"Exists & Non-Empty?"}
    E -- "No" --> STUB["IMPL_STUB / exists=False"]
    E -- "Yes" --> D{"File Extension"}
    D -- ".py / .pyi" --> PY["_analyze_python()<br/>ast.parse + tokenize"]
    D -- ".feature" --> GH["_analyze_gherkin()<br/>Feature / Scenario / Then"]
    D -- "All Other Files" --> PG["_analyze_pygments()<br/>500+ Lexers + Universal Fallback"]
    PY --> SEC["scan_secrets(raw)"]
    GH --> SEC
    PG --> SEC
    SEC --> RES["CodeAuditResult<br/>(symbols_found, findings, stripped_code, real_assertions, skipped_tests)"]
```

## 1. Python AST + `tokenize` Analysis (`_analyze_python`)

For `.py` and `.pyi` files, `didsemver` combines structural AST inspection with exact lexical tokenization:

1. **Syntax & Scope Walking (`ast.parse`)**:
   - Syntax errors emit `IMPL_SYNTAX` immediately.
   - `_walk_scope()` traverses top-level statements, `ClassDef`, `FunctionDef`, `AsyncFunctionDef`, and nested `If`/`Try`/`With`/`AsyncWith` blocks, recording both short names (`fn`) and qualified names (`ClassName.fn`) into `symbols_found`.
2. **Stub Detection (`IMPL_STUB`)**:
   - Strips leading docstrings from function bodies.
   - Unless decorated with an entry in `cfg.analysis.exempt_stub_decorators` (default: `abstractmethod`, `overload`), flags empty bodies, `pass`-only or `...` (`Ellipsis`)-only bodies, and single-statement `raise NotImplementedError` (or any marker in `stub_markers` + `extra_stub_markers`).
3. **Test Integrity (`TEST_TAUTOLOGY`, `TEST_SKIPPED`, `real_assertions`)**:
   - Inspects `ast.Assert` nodes via `_is_tautology()` to reject `assert True` or `x == x` (`TEST_TAUTOLOGY`).
   - Counts real assertions (`ast.Assert`, `self.assert*`, `pytest.raises`, `pytest.warns`).
   - Detects skipped tests via `skip_test_decorators` (`skip`, `xfail`) and `skip_test_calls` (`pytest.skip`, `self.skipTest`, etc.).
4. **Comment & Docstring Stripping (`tokenize.generate_tokens`)**:
   - Scans `tokenize.COMMENT` tokens for unresolved markers (`TODO`, `FIXME`, `XXX`, `HACK`, plus `extra_todo_markers`), emitting `IMPL_MARKER`.
   - Drops all `COMMENT` tokens and triple-quoted string literals (`"""..."""`, `'''...'''`) to build `stripped_code`.

## 2. Pygments 500+ Language Lexer & Universal Fallback (`_analyze_pygments`)

For all non-Python, non-Gherkin files, `didsemver` uses a zero-allowlist pipeline (`lang_detector/` + `_analyze_pygments()`):

1. **Binary Sniffing (`is_binary_file`)**: Reads up to `cfg.analysis.binary_sniff_bytes` (default `4096`) to reject binary assets before lexing.
2. **Lexer Resolution (`resolve_lexer`)**: Resolves a Pygments lexer across 500+ languages using filename patterns and `#!` shebang inspection, excluding non-code formats listed in `cfg.analysis.non_code_lexer_names` (e.g., `json`, `yaml`, `markdown`).
3. **Comment Stripping**:
   - When a Pygments lexer is available, tokens in `pygments.token.Comment` are scanned for `IMPL_MARKER` and excluded from `stripped_code`.
   - For unknown/custom DSLs (`lexer is None`), lines are split on common single-line comment delimiters (`//`, `#`, `--`) to strip comments and preserve code heads.
4. **Universal Symbol & Assertion Extraction**:
   - `extract_universal_symbols()` extracts function, class, struct, and module symbols across languages.
   - Empty `{}` function bodies (`fn`, `function`, `func`) and `stub_markers` (`todo!`, `unimplemented!`, `NotImplementedError`) emit `IMPL_STUB`.
   - Counts real assertions (`expect(`, `assert(`, `assert_eq(`, `assert_ne(`, `t.Fatal(`, `t.Error(`, `.should`) outside import lines, and detects `skip_test_calls` (`it.skip`, `test.skip`, `describe.skip`, `xit`, `xtest`, `t.Skip`).

## 3. Gherkin BDD Analysis (`_analyze_gherkin`)

For `.feature` files, `_analyze_gherkin()` validates executable BDD specifications:

- Extracts `Feature:` and `Scenario:` / `Scenario Outline:` titles into `symbols_found`.
- Emits `IMPL_SYNTAX` if `Feature:` is missing and `IMPL_STUB` if zero `Scenario:` blocks exist.
- Counts `Then ` steps as `real_assertions` so BDD feature files satisfy `0x02-ALP` assertion requirements.

## 4. Comment-Immunity vs. Secret Scanning

`didsemver` intentionally applies **different** text views to `K2` pattern rules versus secret detection:

| Check Type | Text Inspected | Rationale |
| :--- | :--- | :--- |
| **`K2` `forbid` (`call`, `pattern`, `term`) on source** | `audit.stripped_code` | **Comment-immunity**: mentioning `eval()` in a comment or docstring explaining *why* it is banned will not trigger a false-positive `INV_FORBID` violation. |
| **`K2` `forbid` on `spec` files** | Raw spec Markdown | Ensures banned terms or patterns do not appear in `.agent-gov/K3_DOMAIN/` specifications. |
| **`IMPL_MARKER` (`TODO`, `FIXME`, etc.)** | Comment tokens only | Unfinished work markers live inside comments and must be surfaced at `0x01-PRT`. |
| **Secret Scanning (`scan_secrets`)** | **Raw** file text | Hardcoded credentials leaked inside comments or docstrings are still security incidents and must never be ignored. |

### Secret Scanning vs. Telemetry Scrubbing

`GovConfig.security.secret_patterns` (`SecretPatternRule`) separates detection from redaction via two boolean flags:

- **`scan: bool = True`**: Evaluated by `scan_secrets()` during `0x02-ALP` to emit `SECRET_LEAK` / `INV_SECRET` violations (e.g., AWS `AKIA...`, OpenAI/Stripe `sk_live_...`, GitHub `ghp_...`, Google `AIza...`, Slack `xox...`, and `BEGIN ... PRIVATE KEY`).
- **`scrub: bool = True`**: Used by telemetry and diagnostic sanitizers to redact sensitive headers (`Bearer ...`, `Basic ...`, URL credentials `user:pass@`, generic `password=...` assignments) from logs without causing noisy false positives during static source scans.

## 5. Configurable Rule Evaluation

Teams can extend analysis and security rules in `.agent-gov/config.yaml` without modifying `didsemver` source code:

- **Additive Extensions**: `analysis.extra_todo_markers`, `analysis.extra_stub_markers`, `analysis.extra_non_source_exts`, `security.extra_secret_patterns`, and `security.extra_dangerous_bash_patterns` append to built-in defaults.
- **`K2` `forbid` & `require` Clauses (`check_alp.py`)**:
  - `forbid.kind: call` compiles `\b<pat>\s*\(`.
  - `forbid.kind: term` compiles case-insensitive `\b<pat>\b`.
  - `forbid.kind: pattern` compiles a custom regex (`REGEX_INVALID` emitted if malformed).
  - `forbid.kind: secrets` invokes `scan_secrets()` across matching `paths`/`exclude_paths` globs.
  - `require` (`when_term` -> `then_term`) verifies that any spec mentioning `when_term` also documents `then_term`, emitting `INV_REQUIRE` otherwise.
