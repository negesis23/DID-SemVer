from __future__ import annotations

REMEDIATION_HINTS: dict[str, str] = {
    "NO_CODE_DELTA": (
        "Modify bound implementation files or run `didsemver doctor --reset-baseline <FEAT>` if "
        "adopting existing code."
    ),
    "CONSENSUS_MISSING": "Run `didsemver swarm --worktree` to collect 3/3 signed Ed25519 subagent receipts.",
    "IMPL_MISSING": (
        "Create the missing `impl.files` / `impl.tests` paths or update bindings via `didsemver "
        "update-feature-spec`."
    ),
    "IMPL_UNBOUND": "Bind at least one source file, test file, or symbol in `impl:` for this rule.",
    "IMPL_STUB": (
        "Replace empty stub bodies, `pass`, `TODO`, or `NotImplementedError` with real "
        "implementation."
    ),
    "IMPL_MARKER": "Resolve remaining `TODO` / `FIXME` / `HACK` markers in the bound source file.",
    "IMPL_SYNTAX": "Fix the syntax error in the bound source file.",
    "SYMBOL_MISSING": "Implement the required AST symbol(s) in `impl.files` or update `impl.symbols`.",
    "TEST_NO_ASSERTIONS": (
        "Add real `assert` / `expect` statements to `impl.tests` (tautologies and empty tests are "
        "rejected)."
    ),
    "TEST_SKIPPED": (
        "Remove `@pytest.mark.skip`, `.skip()`, or `@unittest.skip` decorators from `impl.tests`."
    ),
    "TEST_TAUTOLOGY": (
        "Replace tautological assertions (`assert True`, `x == x`) with meaningful behavioral "
        "checks."
    ),
    "VERIFY_CMD_MISSING": "Set `verify.cmd` in `SPECS.md` (e.g. `pytest -q` or `python3 -m unittest`).",
    "VERIFY_CMD_DISALLOWED": (
        "Use an allowed test/lint binary without shell metacharacters (`&&`, `;`, `|`, `>`)."
    ),
    "VERIFY_FAILED": "Run `verify.cmd` locally, fix failing tests/checks, and re-run `didsemver validate`.",
    "CHECKBOX_INCOMPLETE": "Complete remaining tasks and mark `[x]` via `didsemver check-tasks`.",
    "INV_FORBID": "Remove the forbidden pattern from source code to satisfy the `K2` invariant.",
    "INV_SECRET": (
        "Remove hardcoded secrets/API keys from source code and load them from environment "
        "variables."
    ),
    "INV_REQUIRE": "Add the required architectural pattern or import specified by the `K2` invariant.",
    "SECRET_LEAK": "Remove hardcoded credentials from source code and rotate any exposed keys.",
    "MANIFEST_REQUIRED": "Run `didsemver compile` to generate and sign `.agent-gov/MANIFEST.lock`.",
    "MANIFEST_TAMPERED": (
        "Run `didsemver compile` to re-seal `MANIFEST.lock`, or `didsemver doctor --json` to "
        "inspect tampering."
    ),
    "LEDGER_BROKEN": "Run `didsemver doctor --fix` or inspect `.agent-gov/LEDGER.jsonl` hash chain.",
    "LEDGER_EMPTY": "Run `didsemver compile` to initialize `.agent-gov/LEDGER.jsonl`.",
    "DEP_CYCLE": "Break the circular `depends:` reference between rules in `.agent-gov/`.",
    "REF_DANGLING": "Update `depends:` to reference an active, existing rule ID.",
    "REF_DEPRECATED": "Replace the deprecated rule reference in `depends:` with an active rule ID.",
    "EARS_SYNTAX_INVALID": (
        "Rewrite the EARS requirement using `WHEN/WHILE/IF/WHERE ... THE SYSTEM SHALL ...`."
    ),
    "RISK_UNMITIGATED": "Add a non-empty `mitigation:` to `potential_risk` in the rule YAML.",
    "RISK_INVALID_LEVEL": "Set `potential_risk.level` to one of `LOW`, `MEDIUM`, `HIGH`, or `CRITICAL`.",
    "SPEC_YAML_ERROR": "Fix the YAML syntax error in the referenced governance markdown block.",
    "SPEC_SCHEMA_INVALID": "Fix the invalid YAML schema fields in the referenced rule block.",
    "SPEC_DUPLICATE_ID": "Rename the duplicate rule ID so every rule across `.agent-gov/` is unique.",
    "RULE_ID_COLLISION": "Rename the colliding rule ID across governance files.",
    "FEATURE_FILE_MISSING": (
        "Run `didsemver add-feature <FEAT>` or restore the missing `SPECS.md` / `TASKS.md` file."
    ),
    "PATH_TRAVERSAL": "Replace `..` or absolute paths in `impl:` with project-relative paths.",
    "FILE_TOO_LARGE": (
        "Split the oversized file or adjust `analysis.max_file_size_bytes` in `.didsemver.yaml`."
    ),
    "REGEX_INVALID": "Fix the invalid regular expression in the `K2` rule's `forbid` / `require` pattern.",
}


def get_remediation(code: str, rule_id: str = "") -> str:
    hint = REMEDIATION_HINTS.get(code)
    if hint:
        if "<FEAT>" in hint and rule_id:
            feat_guess = rule_id.split("-")[0] if "-" in rule_id else rule_id
            return hint.replace("<FEAT>", feat_guess)
        return hint
    return "Run `didsemver doctor --fix` and re-run `didsemver validate --strict`."
