# Contributing to DID-SemVer

Thank you for contributing to DID-SemVer! This project enforces strict architectural, formatting, and verification invariants across both its Python codebase and its `.agent-gov/` governance workspace. Please review these guidelines carefully before opening a pull request.

---

## Development Setup

DID-SemVer targets **Python 3.11+** and uses `hatchling` for packaging.

```bash
git clone https://github.com/didsemver/didsemver.git
cd didsemver
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Run the test suite and linters locally:

```bash
# Run all unit tests
PYTHONPATH=src python3 -m unittest discover -s tests -q

# Lint with Ruff (line-length = 110, rules: E, F, I, UP, B)
ruff check src tests

# Type-check with Mypy
mypy src
```

---

## Clean / Hexagonal Architecture

All production code lives under `src/didsemver/` and follows a strict dependency-inverted hexagonal layout:

| Layer | Directory | Responsibilities |
| :--- | :--- | :--- |
| **Domain** | `src/didsemver/domain/` | Pure business models (`models/`), stage gates (`gates/`), governance/commit parsers (`parser/`, `conventional/`), NLG narrator (`narrator/`), topology (`topology/`), domain errors (`errors/`), and port interfaces (`ports/`). Must never import from `adapters/`, `entrypoints/`, or `ui/`. |
| **Application** | `src/didsemver/application/` | Use-case orchestration: brownfield adoption (`adopter/`), diagnostics (`diagnostics/`), doc generation (`doc_generator/`), artifact scaffolding (`generator/`), hook gatekeeper (`hooks/gatekeeper/`), invariant learner (`learner/`), and swarm orchestration (`swarm/`). |
| **Adapters** | `src/didsemver/adapters/` | Concrete I/O implementations: AST/Pygments/secret analysis (`analysis/`), Pydantic configuration (`config/`), Git & release ops (`git/`), AI CLI plugin ecosystem (`plugins/`), Merkle hashing & Ed25519 signing (`security/`), and JSONL telemetry/logs (`telemetry/`). |
| **Entrypoints** | `src/didsemver/entrypoints/` | Thin delivery adapters: lazy-loading CLI (`cli/`), MCP JSON-RPC 2.0 stdio server (`mcp/`), and 24-bit TrueColor Canvas TUI (`tui/`). |
| **Resources** | `src/didsemver/resources/` | Static data and templates: `lexicon.yaml`, `profiles.yaml`, `template_renderer.py`, and Jinja2 templates (`templates/**/*.j2`). |
| **UI** | `src/didsemver/ui/` | Terminal rendering helpers (`console/`, `renderers/`). |
| **Container** | `src/didsemver/container/` | Service container mixins wiring ports and adapters cleanly. |

Keep modules atomic and focused: prefer small, single-responsibility files and mixin decomposition over monolithic modules.

---

## Mandatory Code Policies

Every contribution must adhere to the following non-negotiable codebase policies:

### 1. Zero Module-Level Docstrings Policy
Do **not** place module-level docstrings (`"""..."""` at the top of `.py` files). Start every Python module directly with `from __future__ import annotations` followed by imports. Keep code self-documenting through clear naming, type annotations, and concise inline comments only where non-obvious invariants require explanation.

### 2. Zero Hardcoded Templates Policy
Never embed multi-line Markdown, YAML, shell scripts, TOML, or config templates as Python string literals or f-strings. All generated files—including governance specs, ADRs, RFCs, SOPs, PRDs, Git hooks, changelogs, documentation, and AI CLI plugin manifests—**must** be stored as Jinja2 templates under `src/didsemver/resources/templates/**/*.j2` and rendered via `src/didsemver/resources/template_renderer.py` (or the relevant `jinja_env.py`).

### 3. Zero Magic Numbers Policy
Never hardcode operational thresholds, timeouts, byte limits, character caps, or regex rule lists inside domain, application, or adapter logic. Every configurable parameter **must** be declared on `GovConfig` or one of its typed Pydantic sub-models in `src/didsemver/adapters/config/gov_config.py`:
- `SecurityConfig`
- `SwarmConfig`
- `AnalysisConfig`
- `GitConfig`
- `TelemetryConfig`
- `NarratorConfig`

### 4. Strict `stdout` / `stderr` Separation
- Machine-readable output (`--json`, MCP JSON-RPC 2.0 responses) goes exclusively to `stdout`.
- Diagnostics, Rich panels, and error messages go to `stderr` or appropriate UI renderers without polluting `stdout`.

---

## Conventional Commits

DID-SemVer enforces [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/) via `didsemver git` and Git `commit-msg` hooks.

Format:
```text
<type>[optional scope][!]: <description>

[optional body]

[optional footer(s)]
```

Allowed default `conventional_types` (configured in `GitConfig`):
`feat`, `fix`, `sec`, `perf`, `refactor`, `test`, `docs`, `build`, `ci`, `chore`, `revert`, `style`, `release`.

- Commit headers must not exceed `GitConfig.commit_header_max_chars` (default `100` characters).
- Breaking changes must use `!` after the type/scope or a `BREAKING CHANGE:` footer.

---

## Pull Request Checklist

Before submitting a PR, verify every item below:

- [ ] **Version pinned**: Do not bump `src/didsemver/__init__.py` unless you are cutting an approved release.
- [ ] **Architecture respected**: Domain layer has zero imports from `adapters/`, `entrypoints/`, or `ui/`.
- [ ] **Zero module-level docstrings**: Every new or modified `.py` file begins with `from __future__ import annotations` with no top-of-file docstring.
- [ ] **Zero hardcoded templates**: Any new generated output uses `src/didsemver/resources/templates/**/*.j2`.
- [ ] **Zero magic numbers**: New limits, timeouts, or pattern lists are parameterized in `GovConfig` (`src/didsemver/adapters/config/gov_config.py`).
- [ ] **Tests pass**: `PYTHONPATH=src python3 -m unittest discover -s tests -q` exits `0` with all tests passing.
- [ ] **Lint & Types pass**: `ruff check src tests` and `mypy src` report zero errors.
- [ ] **Governance & Docs**: If you added or changed CLI commands, MCP tools, or `GovConfig` fields, update `CHANGELOG.md` and relevant documentation.
- [ ] **Conventional Commit**: All commit messages pass `validate_commit_message`.
