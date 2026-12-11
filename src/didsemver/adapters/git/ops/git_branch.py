from __future__ import annotations

from pathlib import Path
from typing import Any

from didsemver.adapters.git.ops.ensure_git_repo import ensure_git_repo
from didsemver.adapters.git.ops.is_safe_git_arg import _is_safe_git_arg
from didsemver.adapters.git.ops.ops_constants import PROTECTED_BRANCHES
from didsemver.adapters.git.ops.run_git import _run_git


def git_branch(
    project_root: Path,
    action: str = "list",
    name: str | None = None,
    force: bool = False,
) -> dict[str, Any]:
    ensure_git_repo(project_root)
    if action == "list":
        _, out, _ = _run_git(project_root, ["branch", "-a"])
        return {"ok": True, "branches": [ln.strip() for ln in out.splitlines() if ln.strip()]}
    if action == "create" and name:
        if not _is_safe_git_arg(name):
            return {"ok": False, "error": f"Invalid branch name `{name}`"}
        rc, out, err = _run_git(project_root, ["checkout", "-b", name])
        return {"ok": rc == 0, "branch": name, "output": out or err}
    if action == "switch" and name:
        if not _is_safe_git_arg(name):
            return {"ok": False, "error": f"Invalid branch name `{name}`"}
        rc, out, err = _run_git(project_root, ["checkout", name])
        return {"ok": rc == 0, "branch": name, "output": out or err}
    if action == "delete" and name:
        if not _is_safe_git_arg(name):
            return {"ok": False, "error": f"Invalid branch name `{name}`"}
        if name in PROTECTED_BRANCHES and not force:
            return {
                "ok": False,
                "error": f"Branch Protection Veto: cannot delete protected branch `{name}` without --force",
            }
        rc, out, err = _run_git(project_root, ["branch", "-D" if force else "-d", name])
        return {"ok": rc == 0, "branch": name, "output": out or err}
    return {"ok": False, "error": f"Unsupported or incomplete branch action `{action}` (name={name})"}
