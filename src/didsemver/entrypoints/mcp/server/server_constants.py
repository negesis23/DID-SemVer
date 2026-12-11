from __future__ import annotations

_ROLE_ALIASES = {
    "feature-worker": "feature-implementer",
    "worker": "feature-implementer",
    "implementer": "feature-implementer",
    "auditor": "security-auditor",
    "security": "security-auditor",
    "verify": "verifier",
}

TOOLS = [
    {
        "name": "didsemver_scan",
        "description": (
            "Scan .agent-gov/ + source AST and return Dual-Layer DID-SemVer, violations, and "
            "Merkle root."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {"root": {"type": "string"}, "stage": {"type": "string"}},
        },
    },
    {
        "name": "didsemver_resolve",
        "description": "Resolve a Layer-1 short SemVer or 6-char gov_digest to its Layer-2 full vector.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string"},
                "query": {"type": "string"},
                "identifier": {"type": "string"},
                "version": {"type": "string"},
            },
        },
    },
    {
        "name": "didsemver_validate",
        "description": "Read-only stage-gate evaluation (AST, stubs, K2, assertions) with zero mutation.",
        "inputSchema": {
            "type": "object",
            "properties": {"root": {"type": "string"}, "stage": {"type": "string"}},
        },
    },
    {
        "name": "didsemver_compile_bump",
        "description": (
            "Run gatekeeper compilation, sign MANIFEST.lock with Ed25519, and append hash-chained "
            "LEDGER.jsonl."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string"},
                "stage": {"type": "string"},
                "bump_override": {"type": "string", "enum": ["MAJOR", "MINOR", "PATCH"]},
                "dry_run": {"type": "boolean"},
                "strict": {"type": "boolean"},
            },
        },
    },
    {
        "name": "didsemver_demote",
        "description": (
            "Demote governance stage to a lower stage (e.g. 0x03-BET) with a mandatory audit "
            "reason in LEDGER.jsonl."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string"},
                "stage": {"type": "string"},
                "reason": {"type": "string"},
            },
            "required": ["stage", "reason"],
        },
    },
    {
        "name": "didsemver_verify_integrity",
        "description": "Verify Ed25519 MANIFEST.lock signature and LEDGER.jsonl hash-chain integrity.",
        "inputSchema": {"type": "object", "properties": {"root": {"type": "string"}}},
    },
    {
        "name": "didsemver_learn_invariant",
        "description": "Record a recurring agent mistake as a permanent K2 invariant rule.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string"},
                "rule_id": {"type": "string"},
                "title": {"type": "string"},
                "pattern": {"type": "string"},
                "message": {"type": "string"},
                "kind": {"type": "string", "default": "pattern"},
            },
            "required": ["rule_id", "title", "pattern", "message"],
        },
    },
    {
        "name": "didsemver_lease",
        "description": (
            "Manage multi-session file leases (acquire, release, list) with stale-lock auto-sweep."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string"},
                "action": {"type": "string", "enum": ["list", "acquire", "release"]},
                "file_path": {"type": "string"},
                "session_id": {"type": "string"},
                "ttl_s": {"type": "integer", "default": 300},
            },
            "required": ["action"],
        },
    },
    {
        "name": "didsemver_blast_radius",
        "description": "Compute transitive reverse-dependency blast radius for a Rule-ID.",
        "inputSchema": {
            "type": "object",
            "properties": {"root": {"type": "string"}, "rule_id": {"type": "string"}},
            "required": ["rule_id"],
        },
    },
    {
        "name": "didsemver_list_features",
        "description": "List all FEAT_* modules with lifecycle status, rule counts, and bound file metrics.",
        "inputSchema": {"type": "object", "properties": {"root": {"type": "string"}}},
    },
    {
        "name": "didsemver_add_prd",
        "description": "Create a Product Requirements Document (PRD.md).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string"},
                "title": {"type": "string"},
                "feature_name": {"type": "string"},
                "problem": {"type": "string"},
                "users": {"type": "string"},
            },
            "required": ["title"],
        },
    },
    {
        "name": "didsemver_add_rfc",
        "description": "Create a numbered RFC proposal (RFC-NNN).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string"},
                "title": {"type": "string"},
                "summary": {"type": "string"},
                "proposal": {"type": "string"},
                "status": {"type": "string"},
            },
            "required": ["title"],
        },
    },
    {
        "name": "didsemver_add_sop",
        "description": "Create a numbered SOP/Runbook (SOP-NNN).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string"},
                "title": {"type": "string"},
                "trigger": {"type": "string"},
                "rollback": {"type": "string"},
            },
            "required": ["title"],
        },
    },
    {
        "name": "didsemver_add_adr",
        "description": "Create a version-bound Architecture Decision Record (ADR-NNN).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string"},
                "title": {"type": "string"},
                "context": {"type": "string"},
                "decision": {"type": "string"},
                "consequences": {"type": "string"},
            },
            "required": ["title"],
        },
    },
    {
        "name": "didsemver_add_feature",
        "description": (
            "Scaffold a new FEAT_* module with optional full spec bindings (files, tests, symbols, "
            "verify_cmd, constraint, ears, potential_risk) so zero manual SPECS.md editing is "
            "needed."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string"},
                "feature_name": {"type": "string"},
                "name": {"type": "string"},
                "feature": {"type": "string"},
                "files": {"type": "array", "items": {"type": "string"}},
                "tests": {"type": "array", "items": {"type": "string"}},
                "symbols": {"type": "array", "items": {"type": "string"}},
                "verify_cmd": {"type": "string"},
                "constraint": {"type": "string"},
                "verification": {"type": "string"},
                "depends": {"type": "array", "items": {"type": "string"}},
                "ears": {"type": "array", "items": {"type": "string"}},
                "branch": {"type": "string"},
                "issue": {"type": "string"},
                "potential_risk": {"type": "object"},
                "force": {"type": "boolean"},
            },
        },
    },
    {
        "name": "didsemver_update_feature_spec",
        "description": (
            "Update an existing FEAT_* SPECS.md YAML block (impl.files, impl.tests, impl.symbols, "
            "verify.cmd, constraint, ears, potential_risk, checkboxes) without manual file "
            "editing."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string"},
                "feature_name": {"type": "string"},
                "name": {"type": "string"},
                "feature": {"type": "string"},
                "rule_id": {"type": "string"},
                "files": {"type": "array", "items": {"type": "string"}},
                "tests": {"type": "array", "items": {"type": "string"}},
                "symbols": {"type": "array", "items": {"type": "string"}},
                "verify_cmd": {"type": "string"},
                "constraint": {"type": "string"},
                "verification": {"type": "string"},
                "depends": {"type": "array", "items": {"type": "string"}},
                "ears": {"type": "array", "items": {"type": "string"}},
                "branch": {"type": "string"},
                "issue": {"type": "string"},
                "potential_risk": {"type": "object"},
                "check_specs": {"type": "boolean", "default": False},
                "spec_file": {"type": "string", "default": "SPECS.md"},
            },
        },
    },
    {
        "name": "didsemver_add_rule",
        "description": (
            "Append a structured [RULE: ...] YAML block to an existing FEAT_* spec file without "
            "manual markdown editing."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string"},
                "feature_name": {"type": "string"},
                "name": {"type": "string"},
                "feature": {"type": "string"},
                "rule_id": {"type": "string"},
                "title": {"type": "string"},
                "target": {"type": "string"},
                "files": {"type": "array", "items": {"type": "string"}},
                "tests": {"type": "array", "items": {"type": "string"}},
                "symbols": {"type": "array", "items": {"type": "string"}},
                "verify_cmd": {"type": "string"},
                "potential_risk": {"type": "object"},
                "spec_file": {"type": "string", "default": "SPECS.md"},
            },
            "required": ["rule_id", "title"],
        },
    },
    {
        "name": "didsemver_check_tasks",
        "description": (
            "Mark [ ] -> [x] in FEAT_*/TASKS.md and SPECS.md cleanly via MCP before 0x04-RCD "
            "promotion."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string"},
                "feature_name": {"type": "string"},
                "name": {"type": "string"},
                "feature": {"type": "string"},
                "tasks": {"type": "array", "items": {"type": "string"}},
                "all_tasks": {"type": "boolean", "default": True},
                "check_specs": {"type": "boolean", "default": True},
            },
        },
    },
    {
        "name": "didsemver_deprecate_feature",
        "description": "Mark a FEAT_* module as deprecated without breaking historical ledger.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string"},
                "feature_name": {"type": "string"},
                "name": {"type": "string"},
                "feature": {"type": "string"},
            },
        },
    },
    {
        "name": "didsemver_remove_feature",
        "description": "Archive or purge a FEAT_* module after checking reverse dependencies.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string"},
                "feature_name": {"type": "string"},
                "name": {"type": "string"},
                "feature": {"type": "string"},
                "archive": {"type": "boolean", "default": True},
                "force": {"type": "boolean", "default": False},
            },
        },
    },
    {
        "name": "didsemver_diff",
        "description": "Compare live governance rules and source Merkle against MANIFEST.lock.",
        "inputSchema": {"type": "object", "properties": {"root": {"type": "string"}}},
    },
    {
        "name": "didsemver_doctor",
        "description": "Diagnose and optionally repair governance anomalies.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string"},
                "fix": {"type": "boolean", "default": False},
                "reset_baseline_feature": {"type": "string"},
            },
        },
    },
    {
        "name": "didsemver_adopt",
        "description": (
            "Retroactively adopt an existing brownfield codebase into .agent-gov/ with AST "
            "discovery, baseline Merkle reset, legacy debt quarantine, and optional isolated "
            "subagents."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string"},
                "profile": {"type": "string"},
                "dry_run": {"type": "boolean", "default": False},
                "use_subagents": {"type": "boolean", "default": False},
                "runner_cmd": {"type": "string"},
            },
        },
    },
    {
        "name": "didsemver_dispatch_subagent",
        "description": (
            "Dispatch isolated ephemeral subagent(s) with watchdog circuit breaker and Ed25519 "
            "receipts. Roles: feature-implementer, verifier, security-auditor."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string"},
                "feature": {"type": "string"},
                "feature_name": {"type": "string"},
                "name": {"type": "string"},
                "role": {"type": "string"},
                "agent_role": {"type": "string"},
                "runner_cmd": {"type": "string"},
            },
        },
    },
    {
        "name": "didsemver_generate_docs",
        "description": (
            "Generate docs/ (ARCHITECTURE, INTERFACE_REFERENCE, ARCH_INVARIANTS, "
            "SUBAGENT_CATALOG), llms.txt, llms-full.txt, .well-known/agent.json, CHANGELOG.md, and "
            ".agent-gov/LEAN_INDEX.md."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string"},
                "include_changelog": {"type": "boolean", "default": True},
                "include_index": {"type": "boolean", "default": True},
            },
        },
    },
    {
        "name": "didsemver_promote_pipeline",
        "description": (
            "Run progressive stage-gate compilation from current stage up to target_stage "
            "(0x01-PRT..0x05-PRD), optionally checking tasks and dispatching 3-role subagents."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string"},
                "target_stage": {"type": "string", "default": "0x03-BET"},
                "check_tasks": {"type": "boolean", "default": False},
                "dispatch_consensus": {"type": "boolean", "default": False},
            },
        },
    },
    {
        "name": "didsemver_capture_memory",
        "description": "Capture secret-scrubbed memory snapshot and refresh LEAN_INDEX.md.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string"},
                "scope": {"type": "string"},
                "summary": {"type": "string"},
                "payload": {"type": "object"},
            },
            "required": ["scope", "summary"],
        },
    },
    {
        "name": "didsemver_telemetry_tail",
        "description": "Read recent TELEMETRY_LEDGER.jsonl events.",
        "inputSchema": {
            "type": "object",
            "properties": {"root": {"type": "string"}, "limit": {"type": "integer", "default": 20}},
        },
    },
    {
        "name": "didsemver_hook_gate",
        "description": (
            "Evaluate official CLI/Git hook against anti-tamper, file-lease, Conventional Commit, "
            "secret, and invariant gates."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string"},
                "hook_name": {"type": "string"},
                "event": {"type": "string"},
                "hook": {"type": "string"},
                "cli": {"type": "string"},
                "payload": {"type": "object"},
            },
        },
    },
    {
        "name": "didsemver_narrate",
        "description": (
            "Translate any Dual-Layer DID-SemVer vector (or current project version) into polished "
            "human-readable release prose using the configurable lexicon."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string"},
                "vector": {"type": "string"},
                "lang": {"type": "string", "enum": ["en", "id"]},
                "mode": {"type": "string", "enum": ["concise", "narrative"]},
            },
        },
    },
]
