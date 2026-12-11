from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

from didsemver.adapters.config import supported_profiles
from didsemver.adapters.telemetry.ledger import record_telemetry
from didsemver.application.adopter.discover_codebase import discover_codebase
from didsemver.application.adopter.populate_adopted_spec import _populate_adopted_spec
from didsemver.application.adopter.run_adopt_worker import _run_adopt_worker
from didsemver.application.adopter.write_legacy_debt_report import _write_legacy_debt_report
from didsemver.application.diagnostics import doctor_governance
from didsemver.application.generator import add_adr, add_feature, scaffold_governance
from didsemver.application.learner import write_lean_index
from didsemver.domain.compiler import compile_and_bump
from didsemver.domain.models import Category


def adopt_project(
    project_root: Path,
    profile: str | None = None,
    dry_run: bool = False,
    use_subagents: bool = False,
    runner_cmd: str | None = None,
    use_worktree: bool = False,
) -> dict[str, Any]:
    """Execute full brownfield adoption:

    AST discovery, non-destructive scaffold, baseline reset, debt quarantine & optional subagents.
    """
    discovery = discover_codebase(project_root)
    chosen_profile = profile or discovery["detected_profile"]
    if chosen_profile not in supported_profiles():
        raise ValueError(f"Unsupported profile `{chosen_profile}`")

    if dry_run:
        return {
            "ok": True,
            "dry_run": True,
            "profile": chosen_profile,
            "verify_cmd": discovery["detected_verify_cmd"],
            "domains": discovery["domains"],
            "legacy_debt_count": discovery["legacy_debt_count"],
        }

    if not (project_root / ".agent-gov").is_dir():
        scaffold_governance(project_root, profile=chosen_profile)

    adopted_features: list[str] = []
    for dom in discovery["domains"]:
        feat = dom["feature"]
        add_feature(project_root, feat)
        dom_debt = [d for d in discovery["legacy_debt"] if d.get("feature") == feat]
        _populate_adopted_spec(project_root, dom, discovery["detected_verify_cmd"], debt_items=dom_debt)
        adopted_features.append(feat)

    for feat in adopted_features:
        doctor_governance(project_root, reset_baseline_feature=feat) if feat == adopted_features[-1] else None
    debt_path = _write_legacy_debt_report(project_root, discovery)
    adr_dir = project_root / ".agent-gov" / Category.K2_INVARIANT.dir_name / "ADR"
    adr_res = None
    if not adr_dir.is_dir() or not list(adr_dir.glob("ADR-*.md")):
        adr_res = add_adr(
            project_root,
            f"Adopt DID-SemVer Retroactive Governance ({chosen_profile})",
            context=(
                f"Retrofitted {len(adopted_features)} existing domain(s) across "
                f"{discovery['total_files']} source/test files."
            ),
            decision=(
                f"Adopt profile `{chosen_profile}` at 0x00-DRF baseline with quarantined legacy "
                f"debt in LEGACY_DEBT.md."
            ),
            consequences=(
                "Teams ratify specs and resolve quarantined debt incrementally before promoting to "
                "0x02-ALP / 0x03-BET."
            ),
        )

    receipts: list[dict[str, Any]] = []
    if use_subagents and discovery["domains"]:
        roles = ["code-cartographer", "spec-synthesizer", "debt-auditor"]
        with ThreadPoolExecutor(max_workers=min(4, len(discovery["domains"]) * len(roles))) as pool:
            futs = [
                pool.submit(
                    _run_adopt_worker, project_root, dom, role, runner_cmd, use_worktree, project_root,
                )
                for dom in discovery["domains"]
                for role in roles
            ]
            receipts = [f.result().model_dump() for f in as_completed(futs)]

    write_lean_index(project_root)
    snap = compile_and_bump(project_root)
    record_telemetry(
        project_root,
        "BROWNFIELD_ADOPTED",
        "didsemver-adopter",
        {
            "profile": chosen_profile, "features": adopted_features,
            "legacy_debt": discovery["legacy_debt_count"],
        },
        semver=snap.version.format(),
    )

    return {
        "ok": snap.gatekeeper_passed,
        "profile": chosen_profile,
        "short_version": snap.version.short_format(),
        "gov_digest": snap.version.gov_digest(),
        "adopted_features": adopted_features,
        "legacy_debt_file": str(debt_path),
        "legacy_debt_count": discovery["legacy_debt_count"],
        "adr": adr_res,
        "receipts_count": len(receipts),
        "receipts": receipts,
        "gatekeeper_reason": snap.gatekeeper_reason,
    }
