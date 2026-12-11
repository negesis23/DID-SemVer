---
title: Hexagonal Architecture
description: Deep dive into didsemver's atomic Clean/Hexagonal Architecture, dependency rules, ports & adapters, DI container, and Jinja2 template separation.
status: stable
owner: "@didsemver/core-engineers"
last_reviewed: 2026-12-11
tags: [explanation, architecture, hexagonal]
hide:
  - footer
---

# Hexagonal Architecture (`src/didsemver/`)

`didsemver` is structured as an atomic **Clean / Hexagonal (Ports & Adapters)** architecture under `src/didsemver/`. Every module is decomposed into focused, single-responsibility files and mixins to guarantee `<30ms` CLI startup, zero circular imports, deterministic unit testing, and reliable wheel/binary packaging.

```mermaid
flowchart TB
    subgraph Entrypoints["entrypoints/ (Thin Transport)"]
        CLI["cli/ (Lazy Subcommands)"]
        MCP["mcp/ (JSON-RPC stdio)"]
        TUI["tui/ (Canvas2D Framebuffer)"]
    end

    subgraph Container["container/ (DI Wiring)"]
        SC["ServiceContainer + Mixins"]
    end

    subgraph Application["application/ (Use-Case Orchestration)"]
        AD["adopter/"]
        GEN["generator/"]
        DIAG["diagnostics/"]
        DOCG["doc_generator/"]
        LRN["learner/"]
        SWM["swarm/"]
        HKS["hooks/"]
    end

    subgraph Domain["domain/ (Pure Business Logic)"]
        MOD["models/"]
        GTS["gates/"]
        CMP["compiler/"]
        NAR["narrator/"]
        PRS["parser/"]
        CC["conventional/"]
        TOP["topology/"]
        PRT["ports/ (Protocols)"]
    end

    subgraph Adapters["adapters/ (Infrastructure I/O)"]
        ANA["analysis/ (AST, Pygments, Scanner)"]
        SEC["security/ (Ed25519, Merkle)"]
        CFG["config/ (GovConfig, Profiles)"]
        GIT["git/"]
        TEL["telemetry/ (LEDGER.jsonl)"]
        PLG["plugins/"]
    end

    subgraph Resources["resources/ & ui/"]
        RES["templates/*.j2, lexicon.yaml, profiles.yaml"]
        UI["ui/ (stdout vs stderr, NO_COLOR)"]
    end

    Entrypoints --> Container
    Container --> Application
    Entrypoints --> UI
    Application --> Domain
    Application --> Resources
    Adapters -. "implements" .-> PRT
    Container --> Adapters
```

## Layer Responsibilities & Dependency Rules

### 1. `domain/` — Pure Governance Core

The `domain/` package contains pure business rules, value objects, and abstract port definitions:

- **`models/`**: Immutable/validated Pydantic models (`DidSemVer`, `Stage`, `RuleNode`, `RuleSpec`, `GovernanceSnapshot`, `Violation`, `ExecEvidence`, `ManifestModel`). Complex behaviors are composed via atomic mixins (e.g., `DidSemVerFormatMixin`, `DidSemVerGovDigestMixin`, `DidSemVerExplainMixin`, `StageOrderMixin`).
- **`ports/`**: `typing.Protocol` interfaces (`AnalyzerPort`, `GitPort`, `LedgerPort`, `SignerPort`) defining contracts without importing concrete I/O libraries.
- **`gates/`**: Cumulative Stage-Gate evaluators (`run_gates.py`, `check_drf.py` through `check_prd.py`, `detect_dep_cycles.py`).
- **`compiler/`**: Version resolution, Conventional Commit bumping, and manifest sealing (`compile_and_bump.py`, `resolve_version.py`, `validate_governance.py`).
- **`narrator/`**: 3-layer deterministic NLG engine (`narrate_version.py`, `load_lexicon.py`, `join_natural.py`).
- **`parser/`, `conventional/`, `topology/`, `errors/`**: Markdown/YAML frontmatter parsing, commit parsing, safe feature-slug path resolution, and typed domain exceptions (`GateBlockedError`, `SecurityVeto`, `SigningError`, `SpecParseError`).

**Dependency Rule**: `domain/` never imports from `entrypoints/`, `application/`, or `ui/`.

### 2. `application/` — Use-Case Orchestration

Coordinates multi-step workflows across domain logic and adapters:

- **`adopter/`**: Brownfield codebase discovery, runner/profile detection, legacy debt reporting, and worker orchestration.
- **`generator/`**: Scaffolding `.agent-gov/` artifacts (`add_feature.py`, `add_rule.py`, `add_adr.py`, `add_rfc.py`, `add_sop.py`, `add_prd.py`).
- **`diagnostics/`**: Blast radius analysis, governance diffs, health checks (`doctor_governance.py`), and bundle exports.
- **`doc_generator/`**: Generates `ARCHITECTURE.md`, `ARCH_INVARIANTS.md`, `INTERFACE_REFERENCE.md`, `SUBAGENT_CATALOG.md`, `llms.txt`, and `AGENT_CARD.json`.
- **`learner/`**: Records learned invariants and updates `LEAN_INDEX.md`.
- **`swarm/` & `hooks/`**: Multi-agent worktree leases, watchdog circuit breakers, and Git hook installers.

### 3. `adapters/` — Infrastructure & External I/O

Implements the concrete I/O behind domain ports:

- **`analysis/`**: `ast_analyzer/` (Python AST/tokenize, Pygments, Gherkin, secret scanning), `lang_detector/` (binary sniffing, lexer resolution), `scanner/` (`scan_governance.py`, `load_manifest_state.py`).
- **`security/`**: `hasher/` (deterministic Merkle trees over specs and source) and `signing/` (Ed25519 key generation, trust store management, and verification).
- **`config/`**: `GovConfig` Pydantic hierarchy, `load_config.py`, `save_config.py`, and `load_profiles.py`.
- **`git/`, `telemetry/`, `plugins/`**: Subprocess Git wrappers, hash-chained `LEDGER.jsonl`, and IDE/CLI plugin exporters.

### 4. `container/` — Dependency Injection Wiring

`ServiceContainer` (`service_container.py` + domain-scoped mixins) binds concrete adapters to application use cases lazily, avoiding heavy imports until a command actually executes.

### 5. `entrypoints/` & `ui/` — Thin Transport & Output Discipline

- **`entrypoints/cli/`**: `build_parser.py` registers subcommands without importing heavy handlers; `dispatch.py` imports the target command handler on demand.
- **`entrypoints/mcp/`**: Stdio JSON-RPC server exposing governance tools to AI agents.
- **`entrypoints/tui/`**: Custom `Canvas2D` ANSI framebuffer (`canvas2_d.py`) rendering DAG, blast-radius, and swarm views.
- **`ui/`**: Enforces strict stream separation—machine-readable JSON/data goes to `stdout`, while panels, warnings, and errors go to `stderr` (`emit_output.py`, `emit_error.py`, `emit_panel.py`), respecting `NO_COLOR` and `CI` environment variables.

## Jinja2 Template Separation (`resources/`)

All generated Markdown, shell scripts, and configuration files are strictly separated from Python code under `src/didsemver/resources/templates/`:

| Template Group | Directory | Purpose |
| :--- | :--- | :--- |
| `feature/` | `templates/feature/*.j2` | `SPECS.md`, `DESIGN.md`, `CONTRACT.md`, `TASKS.md`, `EDGE_CASES.md`, `VERIFICATION_MATRIX.md` |
| `artifacts/` | `templates/artifacts/*.j2` | `ADR.md`, `RFC.md`, `SOP.md`, `PRD.md`, `RULE_HEADER.md`, `RULE_BLOCK.md` |
| `compiler/` | `templates/compiler/*.j2` | `VERSION_LEDGER_HEADER.md`, `VERSION_LEDGER_ENTRY.md`, `VIOLATIONS.md` |
| `docs/` | `templates/docs/*.j2` | `ARCHITECTURE.md`, `ARCH_INVARIANTS.md`, `llms.txt`, `llms_full.txt` |
| `git/` | `templates/git/*.j2` | `pre_commit.sh`, `commit_msg.sh`, `pre_push.sh`, `CHANGELOG_ENTRY.md`, `RELEASE_NOTES.md` |
| `invariants/` & `kernel/` | `templates/invariants/*.j2`, `templates/kernel/*.j2` | `K1` Meta-Kernel and `K2` Architectural Invariant baselines |
| `plugins/` | `templates/plugins/*.j2` | `AGENTS.md`, `SKILL.md`, `codex.toml`, `cursor_always.mdc` |

### Safe Packaging via `importlib.resources`

Both `src/didsemver/resources/template_renderer.py` and `src/didsemver/application/generator/jinja_env.py` resolve template paths using `importlib.resources.files("didsemver.resources")` rather than fragile `__file__` relative paths:

```python
TEMPLATES_ROOT = Path(str(_pkg_files("didsemver.resources").joinpath("templates")))

@lru_cache(maxsize=1)
def get_jinja_env() -> Environment:
    return Environment(
        loader=FileSystemLoader(str(TEMPLATES_ROOT)),
        autoescape=False,
        keep_trailing_newline=True,
    )
```

`autoescape=False` prevents HTML entity escaping inside Markdown/shell outputs, `keep_trailing_newline=True` preserves POSIX trailing newlines, and `@lru_cache(maxsize=1)` ensures the Jinja2 `Environment` is compiled once per process.
