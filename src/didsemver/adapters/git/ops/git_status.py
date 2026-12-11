from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

from didsemver.adapters.git.ops.ensure_git_repo import ensure_git_repo
from didsemver.adapters.git.ops.run_git import _run_git


def git_status(project_root: Path) -> Dict[str, Any]:
    ensure_git_repo(project_root)
    _, branch, _ = _run_git(project_root, ["rev-parse", "--abbrev-ref", "HEAD"])
    _, porcelain, _ = _run_git(project_root, ["status", "--porcelain"])
    _, wt_raw, _ = _run_git(project_root, ["worktree", "list", "--porcelain"])
    conflicts = [l[3:] for l in porcelain.splitlines() if l[:2] in ("UU", "AA", "DD", "AU", "UA", "DU", "UD")]
    return {
        "branch": branch or "HEAD",
        "dirty_files": [l for l in porcelain.splitlines() if l.strip()],
        "conflicts": conflicts,
        "worktrees_count": sum(1 for l in wt_raw.splitlines() if l.startswith("worktree ")),
    }
