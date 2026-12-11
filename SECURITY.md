# Security Policy

## Supported Versions

Security fixes and vulnerability patches are actively maintained for the following release series:

| Version | Supported | Notes |
| :--- | :--- | :--- |
| `0.1.x` | Yes | Current active development and Beta release series (`0.1.0`). |
| `< 0.1.0` | No | Pre-release development snapshots; unsupported. |

---

## Cryptographic Trust Model (Ed25519 & Hash Chain)

DID-SemVer uses **Ed25519** asymmetric signatures and **SHA-256** hash chaining to guarantee that governance state, feature specifications, and source code proofs cannot be silently altered:

1. **Key Management**:
   - Signing keypairs are generated via `didsemver keys init` and stored under `.agent-gov/.keys/` (private key) and `.agent-gov/trust/<key_id>.pub` (trusted public keys).
   - Private keys **must never** be committed to Git. `didsemver export` explicitly excludes `.agent-gov/.keys/` when creating verifiable audit bundles.
2. **Signed `MANIFEST.lock`**:
   - Every `didsemver compile` or `didsemver promote` signs `.agent-gov/MANIFEST.lock` with the active Ed25519 private key, binding the Dual-Layer DID-SemVer vector, rule digest, and source Merkle root.
3. **Hash-Chained `LEDGER.jsonl`**:
   - Each governance transition appends an entry to `.agent-gov/LEDGER.jsonl` containing the SHA-256 hash of the previous entry (`prev_hash`).
   - Run `didsemver verify` (or MCP tool `didsemver_verify_integrity`) to validate both the Ed25519 signature and the full ledger hash chain.

---

## Anti-Tamper Guarantees (`protected_gov_paths`)

When AI coding agents operate through official CLI hooks (`didsemver hook` / `didsemver_hook_gate`), `GovConfig.protected_gov_paths` enforces an absolute write veto on signed governance trust artifacts:

- `.agent-gov/MANIFEST.lock`
- `.agent-gov/LEDGER.jsonl`
- `.agent-gov/trust/`
- `.agent-gov/SUBAGENT_RECEIPTS/`
- `.agent-gov/.keys/`
- `.agent-gov/FILE_LEASES.json`
- `.agent-gov/WATCHDOG_STATE.json`

Any `PreToolUse` / `BeforeTool` call targeting these paths—whether via file write/edit tools or shell commands—is immediately blocked with a `HOOK_VETO_TAMPER` telemetry event. Governance trust artifacts may only be mutated through verified `didsemver` CLI or MCP commands.

---

## Configurable `SecurityConfig` Controls

All static secret scanning, telemetry scrubbing, and shell command vetoes are parameterized in `SecurityConfig` (`src/didsemver/adapters/config/gov_config.py`):

### 1. Secret Detection & Scrubbing (`secret_patterns` & `extra_secret_patterns`)
Each `SecretPatternRule` defines `name`, `pattern` (regex), `scan` (whether `scan_secrets` flags it in source/content), and `scrub` (whether `scrub_secrets` redacts it). Built-in rules cover:
- AWS Access Keys (`AKIA...`)
- OpenAI / Stripe Secret Keys (`sk_live_...`, `rk_test_...`)
- GitHub Tokens (`ghp_...`, `gho_...`, `ghu_...`, `ghs_...`, `ghr_...`)
- Private Key Blocks (`-----BEGIN ... PRIVATE KEY-----`)
- Google API Keys (`AIza...`)
- Slack Tokens (`xox[baprs]-...`)
- Bearer & Basic Auth headers, URL credentials (`scheme://user:pass@`), and generic credential assignments (`password=`, `api_key=`, `secret_key=`, `access_token=`, `private_key=`).

Projects can append custom rules via `security.extra_secret_patterns` in `.agent-gov/gov_config.yaml`.

### 2. Dangerous Shell Command Veto (`dangerous_bash_patterns` & `extra_dangerous_bash_patterns`)
Hook gatekeepers inspect Bash/shell commands against `BashPatternRule` patterns before execution, blocking:
- Destructive recursive force deletes (`rm -rf`, `rm --recursive --force`)
- Force pushes (`git push --force`, `--force-with-lease`, `-f`)
- Git hook bypasses (`git commit --no-verify`, `-n`, `-c core.hooksPath=...`)
- Unverified remote pipe/process execution (`curl ... | sh`, `bash <(wget ...)`)
- Direct shell mutations of signed governance trust files (`MANIFEST.lock`, `LEDGER.jsonl`, `.agent-gov/trust`, `.keys`, etc.)

### 3. Inline Execution Restrictions (`disallowed_inline_flags`)
By default, `disallowed_inline_flags` restricts inline interpreter flags (`-c`, `-e`, `--eval`) in governed runner/verification contexts to prevent arbitrary un-audited code injection.

---

## Telemetry & Memory Secret Scrubbing

Every event written to `.agent-gov/TELEMETRY_LEDGER.jsonl` (via `record_telemetry`) and every subagent memory snapshot (via `capture_memory`) passes through `scrub_secrets()`. Any substring matching an active rule with `scrub=True` is replaced with `[REDACTED_SECRET]` **before** serialization to disk.

---

## Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

If you discover a vulnerability in DID-SemVer (such as a hook bypass, Ed25519 verification flaw, path traversal in topology resolution, or secret-scrubbing evasion):

1. Open a **GitHub Security Advisory** privately at:
   `https://github.com/didsemver/didsemver/security/advisories/new`
2. Include:
   - Affected version (e.g., `0.1.0`) and Python environment.
   - Step-by-step reproduction instructions or a minimal proof-of-concept.
   - Potential impact and any suggested remediation.

### Response Timeline
- **Acknowledgment**: Within **48 hours** of receipt.
- **Triage & Assessment**: Within **5 business days**.
- **Patch & Disclosure**: We will coordinate a fix and publish a security advisory once a patched release is available.
