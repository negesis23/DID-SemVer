from __future__ import annotations

from pathlib import Path
from typing import Any

from didsemver.adapters.git.ops.ensure_git_repo import ensure_git_repo
from didsemver.adapters.git.ops.ensure_safe_gitignore import ensure_safe_gitignore
from didsemver.adapters.git.ops.is_safe_git_arg import _is_safe_git_arg
from didsemver.adapters.git.ops.run_git import _run_git
from didsemver.adapters.telemetry.ledger import record_telemetry


def git_worktree(
    project_root: Path,
    action: str = "list",
    path: str | None = None,
    branch: str | None = None,
) -> dict[str, Any]:
    ensure_git_repo(project_root)
    if action == "list":
        _, out, _ = _run_git(project_root, ["worktree", "list", "--porcelain"])
        return {
            "ok": True,
            "worktrees": [ln.split(" ", 1)[1] for ln in out.splitlines() if ln.startswith("worktree ")],
        }
    if action == "add" and path:
        if "\x00" in path or ".." in Path(path).parts:
            return {"ok": False, "error": f"Unsafe worktree path `{path}`"}
        wt_path = Path(path) if Path(path).is_absolute() else (project_root / path)
        try:
            wt_path.resolve().relative_to(project_root.resolve())
        except ValueError:
            return {"ok": False, "error": f"Worktree path `{path}` escapes project root"}
        wt_path.parent.mkdir(parents=True, exist_ok=True)
        bname = branch or f"wt/{wt_path.name}"
        rc_head, _, _ = _run_git(project_root, ["rev-parse", "--verify", "HEAD"])
        if rc_head != 0:
            ensure_safe_gitignore(project_root)
            _run_git(project_root, ["add", ".gitignore", ".agent-gov"])
            _run_git(
                project_root,
                ["commit", "-m", "chore(didsemver): initial governance baseline", "--allow-empty"],
            )
        rc, out, err = _run_git(project_root, ["worktree", "add", "-B", bname, str(wt_path)])
        record_telemetry(
            project_root, "GIT_WORKTREE_ADD", "sovereign-git",
            {"path": str(wt_path), "branch": bname, "ok": rc == 0},
        )
        return {"ok": rc == 0, "path": str(wt_path), "branch": bname, "output": out or err}
    if action == "remove" and path:
        if "\x00" in path or ".." in Path(path).parts:
            return {"ok": False, "error": f"Unsafe worktree path `{path}`"}
        rc, out, err = _run_git(project_root, ["worktree", "remove", "--force", path])
        if branch and _is_safe_git_arg(branch):
            _run_git(project_root, ["branch", "-D", branch])
        return {"ok": rc == 0, "output": out or err}
    if action == "prune":
        rc, out, err = _run_git(project_root, ["worktree", "prune"])
        return {"ok": rc == 0, "output": out or err}
    return {"ok": False, "error": f"Unsupported worktree action: {action}"}
