from __future__ import annotations

from pathlib import Path

from didsemver.adapters.git.ops import _run_git


def _last_tag(project_root: Path) -> str | None:
    rc, out, _ = _run_git(project_root, ["describe", "--tags", "--abbrev=0"])
    return out.strip() if rc == 0 and out.strip() else None
