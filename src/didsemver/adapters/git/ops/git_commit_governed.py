from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Optional

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.adapters.git.ops.ensure_git_repo import ensure_git_repo
from didsemver.adapters.git.ops.ensure_safe_gitignore import ensure_safe_gitignore
from didsemver.adapters.git.ops.run_git import _run_git
from didsemver.adapters.telemetry.ledger import record_telemetry
from didsemver.domain.conventional import synthesize_commit_message, validate_commit_message
from didsemver.domain.narrator import narrate_version


def git_commit_governed(
    project_root: Path,
    message: Optional[str] = None,
    stage_all: bool = True,
    dry_run: bool = False,
    sign: bool = False,
) -> Dict[str, Any]:
    ensure_git_repo(project_root)
    snap = scan_governance(project_root)

    raw_msg = (message or "").strip()
    synthesized = not raw_msg or raw_msg.lower() == "auto"
    effective_message = synthesize_commit_message(project_root, snap=snap) if synthesized else raw_msg

    ok_cc, cc_reason = validate_commit_message(effective_message, project_root=project_root)
    if not ok_cc:
        return {"ok": False, "error": cc_reason}

    if not snap.gatekeeper_passed:
        return {"ok": False, "error": f"Gatekeeper blocked commit: {snap.gatekeeper_reason}"}

    short_v, full_v = snap.version.short_format(), snap.version.format()
    human_summary = narrate_version(snap.version, snap=snap, project_root=project_root, mode="concise")
    full_msg = (
        f"{effective_message}\n\n"
        f"Human-Summary: {human_summary}\n"
        f"DID-SemVer-Short: {short_v}\n"
        f"DID-SemVer-Vector: {full_v}\n"
        f"Merkle-AST: {snap.merkle_root}"
    )
    if dry_run:
        return {
            "ok": True,
            "dry_run": True,
            "synthesized": synthesized,
            "short_version": short_v,
            "semver": full_v,
            "message": full_msg,
        }

    ensure_safe_gitignore(project_root)
    if stage_all:
        _run_git(project_root, ["add", "-A"])
    cmd = ["commit", "-m", full_msg, "--allow-empty"]
    if sign:
        cmd.append("-S")
    rc, out, err = _run_git(project_root, cmd)
    record_telemetry(
        project_root,
        "GIT_COMMIT",
        "sovereign-git",
        {"short_version": short_v, "semver": full_v, "synthesized": synthesized, "ok": rc == 0},
    )
    return {
        "ok": rc == 0,
        "synthesized": synthesized,
        "short_version": short_v,
        "semver": full_v,
        "output": out or err,
    }
