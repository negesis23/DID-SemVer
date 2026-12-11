---
title: "SOP-001: Swarm Watchdog Circuit Breaker Recovery"
description: Standard operating procedure for diagnosing and resetting an open Swarm Watchdog circuit breaker.
status: stable
owner: "@didsemver/maintainers"
last_reviewed: 2026-12-10
tags: [governance, runbook, sop]
hide:
  - footer
---

# SOP-001: Swarm Watchdog Circuit Breaker Recovery

## Trigger

A subagent role fails 3 consecutive times with an identical error or exceeds its timeout, opening the circuit breaker in `.agent-gov/WATCHDOG_STATE.json`.

## Procedure

1. Inspect circuit state: `didsemver watchdog status --json`.
2. Review recent failures: `didsemver telemetry --limit 20`.
3. Fix the underlying spec, symbol, or test failure.
4. Reset the circuit breaker: `didsemver watchdog reset --feature FEAT_<NAME>`.
5. Re-run `didsemver swarm` or `didsemver adopt --agents`.
