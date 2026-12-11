# Support & Troubleshooting

Need help using DID-SemVer, diagnosing a gatekeeper failure, or inspecting agent telemetry? Use the self-service diagnostics below before opening an issue.

---

## 1. Run `didsemver doctor`

`didsemver doctor` inspects your `.agent-gov/` workspace for common anomalies—including missing directories, orphan `features.json` entries, missing Ed25519 keys, uninstalled Git hooks, and active governance violations.

```bash
# Diagnose governance health
didsemver doctor

# Machine-readable JSON output
didsemver --json doctor

# Automatically repair orphan features.json metadata
didsemver doctor --fix

# Reset baseline_source_merkle for a specific adopted feature
didsemver doctor --reset-baseline-feature FEAT_CORE
```

You can also invoke `didsemver_doctor` directly through the MCP server.

---

## 2. Inspect `TELEMETRY_LEDGER.jsonl`

Every hook veto, subagent dispatch, lease conflict, and governance event is logged (with secrets scrubbed to `[REDACTED_SECRET]`) in `.agent-gov/TELEMETRY_LEDGER.jsonl`.

```bash
# Tail the most recent 20 telemetry events (default TelemetryConfig.tail_limit)
didsemver telemetry

# Tail a custom number of events
didsemver telemetry --limit 50
```

Or via MCP using `didsemver_telemetry_tail`. Common veto event types to look for:
- `HOOK_VETO_TAMPER`: An AI agent attempted to directly edit a path in `GovConfig.protected_gov_paths`.
- `HOOK_VETO_BASH`: A shell command matched `SecurityConfig.dangerous_bash_patterns`.
- `HOOK_VETO_LEASE`: Another active session holds a TTL file lease on the target file (inspect with `didsemver lease list`).
- `HOOK_VETO_COMMIT_MSG`: Commit message failed Conventional Commits 1.0.0 validation.

---

## 3. Verify Cryptographic Integrity & Circuit Breakers

If `compile`, `promote`, or `swarm` behaves unexpectedly:

```bash
# Verify Ed25519 MANIFEST.lock signature and LEDGER.jsonl hash chain
didsemver verify

# Compare live rules and source Merkle against MANIFEST.lock
didsemver diff

# Check if the Swarm Watchdog circuit breaker has tripped (default max failures: 3)
didsemver watchdog status
# After fixing the root cause, reset the circuit breaker:
didsemver watchdog reset
```

---

## 4. Export a Diagnostic Bundle

When sharing governance state for debugging (without leaking private keys):

```bash
didsemver export
```

This generates a verifiable `.zip` bundle of `.agent-gov/` while explicitly excluding `.agent-gov/.keys/`.

---

## 5. Reporting Issues

If `didsemver doctor` and `didsemver verify` do not resolve your issue:

1. Search existing issues at `https://github.com/didsemver/didsemver/issues`.
2. Open a new issue with:
   - Output of `didsemver --version` and `python3 --version`
   - Sanitized output of `didsemver --json doctor`
   - Relevant `TELEMETRY_LEDGER.jsonl` entries (already secret-scrubbed)
   - Minimal steps to reproduce

For security-sensitive bugs, do **not** open a public issue—follow [SECURITY.md](SECURITY.md) instead.
