---
title: "ADR-001: Hexagonal src/ Package Architecture"
description: Architectural decision record for adopting src/ layout, lazy CLI loading, and importlib.resources.
status: stable
owner: "@didsemver/core-engineers"
last_reviewed: 2026-12-10
tags: [governance, adr]
hide:
  - footer
---

# ADR-001: Hexagonal `src/` Package Architecture

- **Status**: Accepted
- **Date**: 2026-12-10

## Context

A flat package root and monolithic `cli.py` caused slow startup times, tight coupling between argument parsing and I/O, and fragile relative paths to YAML/Jinja2 assets.

## Decision

Adopt a `src/didsemver/` Hexagonal layout (`domain/`, `application/`, `adapters/`, `entrypoints/`, `resources/`, `ui/`) with lazy CLI subcommand imports, `typing.Protocol` ports, and `importlib.resources` asset loading.

## Consequences

- `didsemver --version` executes in `<30ms`.
- Wheels and standalone binaries bundle `profiles.yaml` and `templates/` reliably.
- Unit tests run against `src/` without accidental root-directory shadowing.
