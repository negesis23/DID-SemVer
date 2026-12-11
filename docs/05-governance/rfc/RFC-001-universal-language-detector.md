---
title: "RFC-001: Universal Zero-Allowlist Language Detector"
description: Design proposal for dynamic 500+ language and unknown-DSL source analysis.
status: stable
owner: "@didsemver/core-engineers"
last_reviewed: 2026-12-10
tags: [governance, rfc]
hide:
  - footer
---

# RFC-001: Universal Zero-Allowlist Language Detector

- **Status**: Accepted

## Summary

Replace hardcoded extension allowlists (`SOURCE_EXTS`) with dynamic binary filtering, Pygments lexer resolution, `#!` shebang guessing, and structural unknown-language fallback so `didsemver` supports any existing or future programming language out of the box.
