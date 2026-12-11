from __future__ import annotations

from pathlib import Path
from typing import Any

from didsemver.adapters.git.ops.ensure_git_repo import ensure_git_repo
from didsemver.adapters.git.ops.git_conflict_detect_and_resolve import git_conflict_detect_and_resolve
from didsemver.adapters.git.ops.run_git import _run_git


def git_merge_governed(
    project_root: Path,
    source_branch: str,
    strategy: str = "invariant-wins",
) -> dict[str, Any]:
    if not source_branch:
        return {"ok": False, "error": "Missing source branch (`--name <branch>`)"}
    ensure_git_repo(project_root)
    rc, out, err = _run_git(project_root, ["merge", "--no-ff", source_branch])
    if rc != 0:
        res = git_conflict_detect_and_resolve(project_root, strategy=strategy)
        if not res["remaining"]:
            _run_git(project_root, ["commit", "--no-edit"])
            return {"ok": True, "auto_resolved": res["resolved"], "branch": source_branch}
        return {"ok": False, "conflicts": res["remaining"], "output": err}
    return {"ok": True, "output": out, "branch": source_branch}
