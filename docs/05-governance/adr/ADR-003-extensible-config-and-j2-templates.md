---
title: "ADR-003: Extensible Config & Jinja2 Templates"
description: Architecture decision record for centralizing policy knobs in Pydantic GovConfig models and separating all generated artifacts into Jinja2 templates.
status: stable
owner: "@didsemver/core-engineers"
last_reviewed: 2026-12-11
tags: [governance, adr, config, templates]
hide:
  - footer
---

# ADR-003: Extensible Config & Jinja2 Templates

- **Status**: Accepted
- **Date**: 2026-12-11

## Context

Hardcoding security regexes, stub markers, verification command allowlists, and Markdown/shell templates inside Python modules makes governance policies rigid, risks HTML/escaping bugs, and forces code changes whenever a repository adopts a new language, test runner, or documentation format.

## Decision

1. **Typed, Additive `GovConfig` (`adapters/config/gov_config.py`)**:
   - Centralize all tunable parameters into Pydantic v2 models (`SecurityConfig`, `SwarmConfig`, `AnalysisConfig`, `GitConfig`, `TelemetryConfig`, `NarratorConfig`, and top-level `GovConfig`) with `extra="ignore"` for forward-compatible `.agent-gov/config.yaml` loading.
   - Provide `extra_*` additive lists (`extra_secret_patterns`, `extra_dangerous_bash_patterns`, `extra_todo_markers`, `extra_stub_markers`, `extra_non_source_exts`, `extra_conventional_types`) so projects extend defaults without overwriting them.
2. **Externalized Jinja2 Templates (`resources/templates/*.j2`)**:
   - Store all generated Markdown specs, ADRs, RFCs, SOPs, ledger entries, Git hooks, and AI plugin manifests as `.j2` files under `src/didsemver/resources/templates/`.
   - Render exclusively via `importlib.resources` (`resources/template_renderer.py` and `application/generator/jinja_env.py`) with `autoescape=False` and `keep_trailing_newline=True`.

## Consequences

- **Zero-code customization**: Repositories tailor secret scanning, allowed `verify.cmd` binaries, and narrator locales purely through `.agent-gov/config.yaml`.
- **Clean separation of concerns**: Domain and application modules contain orchestration logic only, never multi-line Markdown or shell string literals.
- **Reliable distribution**: `importlib.resources` guarantees templates resolve identically from editable installs, wheels, and frozen binaries.
