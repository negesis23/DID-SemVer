from __future__ import annotations

from pathlib import Path

from didsemver.adapters.git.ops.ensure_safe_gitignore import ensure_safe_gitignore
from didsemver.adapters.git.ops.run_git import _run_git


def ensure_git_repo(project_root: Path) -> bool:
    rc, _, _ = _run_git(project_root, ["rev-parse", "--is-inside-work-tree"])
    if rc != 0:
        _run_git(project_root, ["init"], check=True)
        _run_git(project_root, ["config", "user.name", "DID-SemVer Sovereign"], check=False)
        _run_git(project_root, ["config", "user.email", "didsemver@agent-gov.local"], check=False)
        ensure_safe_gitignore(project_root)
        return True
    return False
