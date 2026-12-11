from __future__ import annotations

from pathlib import Path
from typing import Any

from didsemver.adapters.git.ops.ensure_git_repo import ensure_git_repo
from didsemver.adapters.git.ops.git_status import git_status
from didsemver.adapters.git.ops.run_git import _run_git


def git_conflict_detect_and_resolve(
    project_root: Path,
    strategy: str = "detect",
    target_file: str | None = None,
) -> dict[str, Any]:
    ensure_git_repo(project_root)
    conflicts = git_status(project_root)["conflicts"]
    if strategy == "detect":
        return {"ok": True, "conflicts": conflicts, "count": len(conflicts)}
    resolved: list[str] = []
    for rel in ([target_file] if target_file else conflicts):
        if not rel:
            continue
        is_kernel_or_inv = "01_META_KERNEL" in rel or "02_ARCH_INVARIANTS" in rel
        use_ours = strategy == "ours" or (strategy == "invariant-wins" and is_kernel_or_inv)
        rc, _, _ = _run_git(project_root, ["checkout", "--ours" if use_ours else "--theirs", "--", rel])
        if rc == 0:
            _run_git(project_root, ["add", "--", rel])
            resolved.append(rel)
    rem = git_status(project_root)["conflicts"]
    return {"ok": len(rem) == 0, "strategy": strategy, "resolved": resolved, "remaining": rem}
