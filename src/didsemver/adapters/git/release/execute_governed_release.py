from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Optional

from didsemver.adapters.git.ops import git_commit_governed, git_tag_semver
from didsemver.adapters.git.release.generate_changelog import generate_changelog
from didsemver.adapters.git.release.generate_release_notes import generate_release_notes
from didsemver.application.doc_generator import generate_all_docs
from didsemver.application.swarm.orchestrator import list_receipts, run_consensus_swarm
from didsemver.domain.compiler import compile_and_bump
from didsemver.domain.models import Stage


def execute_governed_release(project_root: Path, stage_code: Optional[str] = None, dry_run: bool = False) -> Dict[str, Any]:
    st = Stage.from_code(stage_code) if stage_code else None
    snap = compile_and_bump(project_root, promote_stage=st, dry_run=dry_run)
    if not snap.gatekeeper_passed:
        return {"ok": False, "stage": "compile", "error": snap.gatekeeper_reason}

    short_v = snap.version.short_format()
    if dry_run:
        return {"ok": True, "dry_run": True, "short_version": short_v, "version": snap.version.format()}

    swarm_res = run_consensus_swarm(project_root, use_worktree=True)
    if swarm_res["blocked_features"]:
        return {"ok": False, "stage": "swarm", "blocked": swarm_res["blocked_features"]}

    generate_changelog(project_root, write_file=True)
    docs_files = generate_all_docs(project_root, receipts=list_receipts(project_root))
    generate_release_notes(project_root, write_file=True)
    commit_res = git_commit_governed(project_root, f"release(didsemver): v{short_v}")
    if not commit_res.get("ok"):
        return {"ok": False, "stage": "commit", "error": commit_res.get("error", "git commit failed")}
    tag_res = git_tag_semver(project_root, force=True, moving_minor=True)
    return {
        "ok": True,
        "short_version": short_v,
        "version": snap.version.format(),
        "tag": tag_res.get("tag"),
        "tags": tag_res.get("tags", []),
        "docs_count": len(docs_files),
        "commit_ok": commit_res.get("ok"),
    }
