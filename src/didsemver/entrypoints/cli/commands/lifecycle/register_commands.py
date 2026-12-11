from __future__ import annotations

import argparse


def register_commands(sub: argparse._SubParsersAction, common: argparse.ArgumentParser) -> None:
    def _add(name: str, help_text: str) -> argparse.ArgumentParser:
        return sub.add_parser(name, help=help_text, description=help_text, parents=[common])

    s_af = _add("add-feature", "Scaffold a new FEAT_* specification directory with anti-collision prefix")
    s_af.add_argument("name", help="Feature name (e.g. BILLING or FEAT_BILLING)")
    s_af.add_argument(
        "--force", action="store_true", help="Overwrite existing feature files and refresh baseline",
    )

    _add("list-features", "List all FEAT_* modules with lifecycle status and bound file metrics")

    s_df = _add("deprecate-feature", "Mark a FEAT_* module as deprecated")
    s_df.add_argument("name", help="Feature name to deprecate")

    s_rf = _add("remove-feature", "Archive or purge a FEAT_* module after reverse-dependency check")
    s_rf.add_argument("name", help="Feature name to remove/archive")
    s_rf.add_argument("--purge", action="store_true", help="Permanently delete instead of archiving")
    s_rf.add_argument("--force", action="store_true", help="Force removal even if other rules depend on it")

    s_ar = _add("add-rule", "Append a structured [RULE: ...] YAML block to a feature spec")
    s_ar.add_argument("--feature", required=True, help="Target feature name")
    s_ar.add_argument("--id", required=True, help="Unique Rule ID (e.g. BILL-02.1)")
    s_ar.add_argument("--title", required=True, help="Human-readable rule title")
    s_ar.add_argument("--target", default="", help="Target description")
    s_ar.add_argument("--files", nargs="*", default=[], help="Bound implementation files")
    s_ar.add_argument("--tests", nargs="*", default=[], help="Bound test files")
    s_ar.add_argument("--symbols", nargs="*", default=[], help="Required AST/Lexer symbols")
    s_ar.add_argument("--verify-cmd", default="", help="Verification command")
    s_ar.add_argument("--risk", default="", help="Potential risk (e.g. 'HIGH: Race condition on checkout')")

    s_adr = _add(
        "add-adr", "Create a version-bound Architecture Decision Record (ADR-NNN) in 02_ARCH_INVARIANTS/ADR/",
    )
    s_adr.add_argument("title", help="Decision title (e.g. Use Ed25519 for manifest signing)")
    s_adr.add_argument("--context", default="", help="Architectural context")
    s_adr.add_argument("--decision", default="", help="Chosen decision")
    s_adr.add_argument("--consequences", default="", help="Trade-offs and consequences")
    s_adr.add_argument("--depends", nargs="*", default=[], help="Referenced Rule IDs")

    s_prd = _add("add-prd", "Create a Product Requirements Document (PRD.md) at project or feature level")
    s_prd.add_argument("title", help="Product or feature title")
    s_prd.add_argument("--feature", default="", help="Optional feature scope (e.g. BILLING)")
    s_prd.add_argument("--problem", default="", help="Problem statement")
    s_prd.add_argument("--users", default="", help="Target users")
    s_prd.add_argument("--metrics", nargs="*", default=None, help="Success metrics")

    s_rfc = _add("add-rfc", "Create a numbered Request for Comments (RFC-NNN) proposal")
    s_rfc.add_argument("title", help="RFC title")
    s_rfc.add_argument("--summary", default="", help="Executive summary")
    s_rfc.add_argument("--motivation", default="", help="Motivation")
    s_rfc.add_argument("--proposal", default="", help="Technical proposal")
    s_rfc.add_argument(
        "--status", default="draft", choices=["draft", "review", "accepted", "rejected"], help="RFC status",
    )

    s_sop = _add("add-sop", "Create a numbered Standard Operating Procedure / Runbook (SOP-NNN)")
    s_sop.add_argument("title", help="SOP / Runbook title")
    s_sop.add_argument("--trigger", default="", help="Operational trigger")
    s_sop.add_argument("--steps", nargs="*", default=None, help="Ordered procedure steps")
    s_sop.add_argument("--rollback", default="", help="Rollback procedure")
