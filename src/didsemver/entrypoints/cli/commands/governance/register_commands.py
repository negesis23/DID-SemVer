from __future__ import annotations

import argparse


def register_commands(sub: argparse._SubParsersAction, common: argparse.ArgumentParser) -> None:
    def _add(name: str, help_text: str) -> argparse.ArgumentParser:
        return sub.add_parser(name, help=help_text, description=help_text, parents=[common])

    from didsemver.adapters.config import supported_profiles

    s_init = _add("init", "Initialize .agent-gov/ governance workspace, Ed25519 keys, and CORE feature")
    s_init.add_argument(
        "--profile", default="generic", choices=supported_profiles(), help="Governance profile",
    )
    s_init.add_argument("--force", action="store_true", help="Overwrite existing governance templates")

    s_val = _add("validate", "Read-only gatekeeper validation (zero mutation of MANIFEST.lock or version)")
    s_val.add_argument("--stage", default=None, help="Target stage to evaluate (e.g. 0x01-PRT)")
    s_val.add_argument("--strict", action="store_true", help="Exit 1 if any BLOCKER violation is found")

    s_st = _add("status", "Alias for read-only governance status & gate check")
    s_st.add_argument("--stage", default=None, help="Target stage to evaluate")
    s_st.add_argument("--strict", action="store_true", help="Exit 1 if any BLOCKER violation is found")

    s_cmp = _add("compile", "Evaluate gates, sign MANIFEST.lock with Ed25519, and bump Dual-Layer DID-SemVer")
    s_cmp.add_argument("--stage", default=None, help="Promote to target stage")
    s_cmp.add_argument(
        "--bump", default=None, choices=["MAJOR", "MINOR", "PATCH"], help="Override SemVer bump",
    )
    s_cmp.add_argument("--strict", action="store_true", help="Exit 1 if gatekeeper fails")
    s_cmp.add_argument("--dry-run", action="store_true", help="Compute next version without writing files")

    s_pro = _add("promote", "Promote governance stage and compile signed MANIFEST.lock")
    s_pro.add_argument(
        "stage", nargs="?", default=None,
        help="Target stage code (e.g. 0x01-PRT, 0x02-ALP, 0x03-BET, 0x04-RCD)",
    )
    s_pro.add_argument("--stage", dest="stage_opt", default=None, help="Target stage code (flag alias)")

    s_dem = _add("demote", "Demote governance stage with mandatory audit reason in LEDGER.jsonl")
    s_dem.add_argument("stage", nargs="?", default=None, help="Target lower stage code")
    s_dem.add_argument("--stage", dest="stage_opt", default=None, help="Target lower stage code (flag alias)")
    s_dem.add_argument("--reason", required=True, help="Audit reason for stage demotion")

    _add("diff", "Compare live rules and source Merkle against MANIFEST.lock")

    s_bl = _add("blast-radius", "Compute transitive reverse-dependency blast radius for a Rule ID")
    s_bl.add_argument("rule_id", help="Rule ID to analyze (e.g. SEC-01.1)")

    s_doc = _add("doctor", "Diagnose governance anomalies, orphan entries, keys, and git hooks")
    s_doc.add_argument(
        "--fix", action="store_true", help="Auto-repair safe anomalies (e.g. orphan features.json)",
    )
    s_doc.add_argument("--reset-baseline", default=None, help="Reset baseline_source_merkle for a feature")

    s_exp = _add("export", "Export verifiable governance audit bundle (.zip, excluding private keys)")
    s_exp.add_argument("--output", default=None, help="Output zip path")

    _add("verify", "Verify Ed25519 MANIFEST.lock signature and LEDGER.jsonl hash chain")

    s_res = _add("resolve", "Resolve Layer-1 short SemVer or 6-char digest to Layer-2 full vector")
    s_res.add_argument("query", help="Short SemVer, digest, or full vector")

    s_lrn = _add("learn", "Record a recurring agent mistake as a permanent K2 invariant rule")
    s_lrn.add_argument("--id", required=True, help="Rule ID (e.g. LRN-10)")
    s_lrn.add_argument("--title", required=True, help="Rule title")
    s_lrn.add_argument("--pattern", required=True, help="Forbidden regex or call pattern")
    s_lrn.add_argument("--message", required=True, help="Violation message")
    s_lrn.add_argument("--kind", default="pattern", choices=["pattern", "call"], help="Match kind")

    _add("index", "Generate <400-token .agent-gov/LEAN_INDEX.md anchor")

    s_ky = _add("keys", "Manage Ed25519 governance signing keys")
    s_ky.add_argument("key_cmd", choices=["init", "status"], help="Key command")

    s_cl = _add("changelog", "Generate Keep-a-Changelog + Conventional Commits CHANGELOG.md")
    s_cl.add_argument("--stdout", action="store_true", help="Print changelog to stdout without writing file")

    _add("docs", "Generate human & machine-readable governance documentation in docs/")
