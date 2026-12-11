from __future__ import annotations

from importlib.resources import files as _pkg_files
from pathlib import Path

PLUGINS_TEMPLATES_DIR = Path(str(_pkg_files("didsemver.resources").joinpath("templates/plugins")))

AGENT_SPECS: list[tuple[str, str, str, str, str]] = [
    (
        "didsemver-orchestrator",
        "Master DID-SemVer v0.1.0 orchestrator fluent in all 30 MCP tools, CLI commands, stage "
        "gates, worktree Git release order, and recovery playbooks.",
        "Read, Write, Edit, Bash, Grep, Glob",
        "",
        "orchestrator",
    ),
    (
        "didsemver-feature-worker",
        "Ephemeral worker scoped strictly to ONE FEAT_* module in .agent-gov/03_DOMAIN_TOPOLOGY/.",
        "Read, Write, Edit, Bash, Grep, Glob", "", "feature_worker",
    ),
    (
        "didsemver-security-auditor",
        "Read-only invariant, secret-leak, and K2 AST veto auditor for DID-SemVer v0.1.0.",
        "Read, Grep, Glob, Bash", "Write, Edit, MultiEdit", "security_auditor",
    ),
    (
        "didsemver-verifier", "AST symbol verifier, real test assertion checker, and verify.cmd runner.",
        "Read, Bash, Grep, Glob", "Write, Edit, MultiEdit", "verifier",
    ),
    (
        "didsemver-conflict-resolver",
        "Deterministic Git merge conflict resolver using invariant-wins strategy.", "Read, Bash, Grep, Glob",
        "WebFetch, WebSearch", "conflict_resolver",
    ),
    (
        "didsemver-doc-synthesizer",
        "Synchronized docs/ generator from .agent-gov/ rules and signed receipts.", "Read, Bash, Grep, Glob",
        "WebFetch, WebSearch", "doc_synthesizer",
    ),
    (
        "didsemver-changelog-scribe", "Keep-a-Changelog 1.1.0 & Dual-Layer RELEASE_NOTES.md scribe.",
        "Read, Bash, Grep, Glob", "WebFetch, WebSearch", "changelog_scribe",
    ),
    (
        "didsemver-devops-releaser",
        "Governed release, SemVer 2.0.0 tag, and worktree consensus swarm releaser.",
        "Read, Bash, Grep, Glob", "WebFetch, WebSearch", "devops_releaser",
    ),
    (
        "didsemver-brownfield-adopter",
        "Retroactively adopt an existing brownfield codebase into .agent-gov/ using "
        "AST/Pygments discovery, baseline Merkle reset, and legacy debt quarantine.",
        "Read, Write, Edit, Bash, Grep, Glob",
        "",
        "brownfield_adopter",
    ),
]

REFERENCE_FILES = ("mcp-cli.md", "brownfield.md", "recovery.md")
