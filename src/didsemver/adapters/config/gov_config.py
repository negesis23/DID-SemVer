from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class SecretPatternRule(BaseModel):
    model_config = ConfigDict(extra="ignore")
    name: str
    pattern: str
    scan: bool = True
    scrub: bool = True


class BashPatternRule(BaseModel):
    model_config = ConfigDict(extra="ignore")
    pattern: str
    description: str


def _default_secret_patterns() -> list[SecretPatternRule]:
    return [
        SecretPatternRule(name="AWS Access Key", pattern=r"AKIA[0-9A-Z]{16}", scan=True, scrub=True),
        SecretPatternRule(
            name="OpenAI/Stripe Secret Key", pattern=r"\b(?:sk|rk)_(?:live|test)_[A-Za-z0-9]{16,}\b",
            scan=True, scrub=True,
        ),
        SecretPatternRule(
            name="GitHub Token", pattern=r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b", scan=True,
            scrub=True,
        ),
        SecretPatternRule(
            name="Private Key Block", pattern=r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----",
            scan=True, scrub=False,
        ),
        SecretPatternRule(name="Google API Key", pattern=r"\bAIza[0-9A-Za-z_-]{35}\b", scan=True, scrub=True),
        SecretPatternRule(
            name="Slack Token", pattern=r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b", scan=True, scrub=True,
        ),
        SecretPatternRule(
            name="Bearer Token", pattern=r"Bearer\s+[A-Za-z0-9\-._~+/]+=*", scan=False, scrub=True,
        ),
        SecretPatternRule(name="Basic Auth", pattern=r"Basic\s+[A-Za-z0-9+/=]{8,}", scan=False, scrub=True),
        SecretPatternRule(
            name="Private Key Full Block",
            pattern=r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z0-9 ]*PRIVATE KEY-----",
            scan=False, scrub=True,
        ),
        SecretPatternRule(
            name="URL Credentials", pattern=r"[a-zA-Z][a-zA-Z0-9+.-]*://[^\s:@/]+:[^\s@/]+@", scan=False,
            scrub=True,
        ),
        SecretPatternRule(
            name="Generic Credential Assignment",
            pattern=(
                r"(?i)(?:password|passwd|api_key|apikey|secret_key|access_token|private_key)"
                r"\s*[=:]\s*['\"]?[^\s'\"]{6,}"
            ),
            scan=False,
            scrub=True,
        ),
    ]


def _default_dangerous_bash_patterns() -> list[BashPatternRule]:
    return [
        BashPatternRule(
            pattern=(
                r"(?:^|[\s;|&/])rm\s+(?:-[a-zA-Z]*r[a-zA-Z]*f|-[a-zA-Z]*f[a-zA-Z]*r|"
                r"-r\s+-f|-f\s+-r|--recursive\s+--force|--force\s+--recursive)\b"
            ),
            description="Destructive recursive force delete (`rm -rf`)",
        ),
        BashPatternRule(
            pattern=r"\bgit\b.*\bpush\b.*(?:--force(?:-with-lease)?|\s-f\b)",
            description="Force push (`git push --force` / `-f`)",
        ),
        BashPatternRule(
            pattern=r"\bgit\b.*(?:\bcommit\b.*(?:--no-verify|\s-n\b)|-c\s+core\.hooksPath=)",
            description="Hook bypass (`git commit --no-verify` / `core.hooksPath`)",
        ),
        BashPatternRule(
            pattern=(
                r"(?:\b(?:curl|wget)\b.*\|\s*(?:sh|bash|zsh|dash|python3?|node)|"
                r"\b(?:sh|bash|zsh|dash|python3?)\s+<\(\s*(?:curl|wget)\b)"
            ),
            description="Unverified remote pipe/process execution",
        ),
        BashPatternRule(
            pattern=(
                r"(?:MANIFEST\.lock|LEDGER\.jsonl|FILE_LEASES\.json|WATCHDOG_STATE\.json|"
                r"SUBAGENT_RECEIPTS|\.agent-gov/(?:trust|\.keys)|\.agent-gov/\*)"
            ),
            description="Direct shell mutation of signed governance trust files",
        ),
    ]


class SecurityConfig(BaseModel):
    model_config = ConfigDict(extra="ignore")
    secret_patterns: list[SecretPatternRule] = Field(default_factory=_default_secret_patterns)
    extra_secret_patterns: list[SecretPatternRule] = Field(default_factory=list)
    dangerous_bash_patterns: list[BashPatternRule] = Field(default_factory=_default_dangerous_bash_patterns)
    extra_dangerous_bash_patterns: list[BashPatternRule] = Field(default_factory=list)
    disallowed_inline_flags: list[str] = Field(default_factory=lambda: ["-c", "-e", "--eval"])


class SwarmConfig(BaseModel):
    model_config = ConfigDict(extra="ignore")
    timeout_s: int = 180
    lease_ttl_s: int = 300
    watchdog_max_failures: int = 3
    summary_max_chars: int = 400
    log_preview_chars: int = 120
    console_max_chars: int = 220
    capsule_max_prompt_chars: int = 6000
    max_workers: int = 4
    allowed_runners: list[str] = Field(default_factory=lambda: ["claude", "agy", "codex", "cursor-agent"])


class AnalysisConfig(BaseModel):
    model_config = ConfigDict(extra="ignore")
    binary_sniff_bytes: int = 4096
    verify_default_timeout_s: int = 60
    verify_output_max_chars: int = 160
    max_debt_items: int = 100
    todo_markers: list[str] = Field(default_factory=lambda: ["TODO", "FIXME", "XXX", "HACK"])
    extra_todo_markers: list[str] = Field(default_factory=list)
    stub_markers: list[str] = Field(default_factory=lambda: [
        "todo!",
        "unimplemented!",
        "NotImplementedError",
    ])
    extra_stub_markers: list[str] = Field(default_factory=list)
    skip_test_decorators: list[str] = Field(default_factory=lambda: ["skip", "xfail"])
    exempt_stub_decorators: list[str] = Field(default_factory=lambda: ["abstractmethod", "overload"])
    skip_test_calls: list[str] = Field(default_factory=lambda: [
        "pytest.skip", "pytest.xfail", "self.skipTest",
        "it.skip", "test.skip", "describe.skip", "xit", "xtest", "t.Skip",
    ])
    non_source_exts: list[str] = Field(default_factory=lambda: [
        ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".bmp", ".tiff", ".svg",
        ".mp3", ".mp4", ".wav", ".ogg", ".webm", ".avi", ".mov",
        ".zip", ".tar", ".gz", ".bz2", ".xz", ".7z", ".rar", ".whl", ".jar", ".war",
        ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
        ".woff", ".woff2", ".ttf", ".otf", ".eot",
        ".exe", ".dll", ".so", ".dylib", ".a", ".o", ".obj", ".pyc", ".pyo", ".class", ".wasm",
        ".lock", ".sum", ".map", ".min.js", ".min.css",
        ".md", ".markdown", ".rst", ".txt", ".adoc", ".tex",
        ".json", ".jsonc", ".json5", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".conf", ".env",
        ".csv", ".tsv", ".parquet", ".sqlite", ".db", ".log",
    ])
    extra_non_source_exts: list[str] = Field(default_factory=list)
    non_code_lexer_names: list[str] = Field(default_factory=lambda: [
        "text only", "json", "json-ld", "yaml", "toml", "ini", "markdown",
        "restructuredtext", "xml", "properties", "csv", "diff", "bbcode",
    ])
    source_dir_hints: list[str] = Field(default_factory=lambda: [
        "src", "lib", "app", "pkg", "internal", "cmd", "crates", "packages",
        "services", "modules", "core", "domain", "api", "workers", "handlers",
        "tests", "test", "__tests__", "spec", "specs", "e2e", "integration", "features",
    ])
    test_dirs: list[str] = Field(default_factory=lambda: [
        "tests", "test", "__tests__", "spec", "specs", "e2e", "integration", "features",
    ])
    test_substrings: list[str] = Field(default_factory=lambda: [
        "test_",
        "_test.",
        ".test.",
        ".spec.",
        "_spec.",
    ])
    test_camel_suffixes: list[str] = Field(default_factory=lambda: ["Test", "Tests", "Spec", "Specs"])
    skip_root_files: list[str] = Field(default_factory=lambda: ["setup.py", "conftest.py", "manage.py"])


class GitConfig(BaseModel):
    model_config = ConfigDict(extra="ignore")
    command_timeout_s: int = 20
    log_limit: int = 15
    changelog_max_commits: int = 50
    changelog_max_releases: int = 25
    commit_header_max_chars: int = 100
    conventional_types: list[str] = Field(default_factory=lambda: [
        "feat", "fix", "sec", "perf", "refactor", "test",
        "docs", "build", "ci", "chore", "revert", "style", "release",
    ])
    extra_conventional_types: list[str] = Field(default_factory=list)


class TelemetryConfig(BaseModel):
    model_config = ConfigDict(extra="ignore")
    tail_limit: int = 20
    memory_list_limit: int = 15
    doc_preview_chars: int = 100
    doc_constraint_chars: int = 80
    slug_max_chars: int = 48


class NarratorConfig(BaseModel):
    model_config = ConfigDict(extra="ignore")
    default_lang: str = "en"
    default_mode: str = "narrative"
    max_inline_items: int = 2
    include_rule_ids: bool = True
    lexicon_override_path: str = ".agent-gov/lexicon.yaml"
    custom_lexicon: dict[str, Any] = Field(default_factory=dict)


class GovConfig(BaseModel):
    model_config = ConfigDict(extra="ignore")
    profile: str = "generic"
    ignore_dirs: list[str] = Field(default_factory=lambda: [
        ".git",
        ".agent-gov",
        "__pycache__",
        "node_modules",
        ".venv",
        "venv",
        "target",
        "dist",
        "build",
    ])
    max_file_bytes: int = 512_000
    allow_verify_cmds: list[str] = Field(default_factory=lambda: [
        "pytest", "python3", "python", "node", "tsx", "ts-node", "vitest", "jest", "mocha",
        "npm", "npx", "yarn", "pnpm", "bun", "deno", "go", "cargo", "make", "just", "zig",
        "mix", "dart", "flutter", "bundle", "rspec", "mvn", "gradle", "gradlew", "ctest",
        "swift", "phpunit", "dotnet", "ruff", "mypy", "eslint", "tsc",
    ])
    protected_gov_paths: list[str] = Field(default_factory=lambda: [
        ".agent-gov/MANIFEST.lock",
        ".agent-gov/LEDGER.jsonl",
        ".agent-gov/trust/",
        ".agent-gov/SUBAGENT_RECEIPTS/",
        ".agent-gov/.keys/",
        ".agent-gov/FILE_LEASES.json",
        ".agent-gov/WATCHDOG_STATE.json",
    ])
    security: SecurityConfig = Field(default_factory=SecurityConfig)
    swarm: SwarmConfig = Field(default_factory=SwarmConfig)
    analysis: AnalysisConfig = Field(default_factory=AnalysisConfig)
    git: GitConfig = Field(default_factory=GitConfig)
    telemetry: TelemetryConfig = Field(default_factory=TelemetryConfig)
    narrator: NarratorConfig = Field(default_factory=NarratorConfig)
