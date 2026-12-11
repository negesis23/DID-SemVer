from __future__ import annotations

from pathlib import Path

from didsemver.adapters.git.ops.ops_constants import SAFE_GITIGNORE_ENTRIES


def ensure_safe_gitignore(project_root: Path) -> None:
    gi = project_root / ".gitignore"
    existing = gi.read_text(encoding="utf-8").splitlines() if gi.exists() else []
    missing = [e for e in SAFE_GITIGNORE_ENTRIES if e not in existing]
    if missing:
        gi.write_text("\n".join(existing + missing) + "\n", encoding="utf-8")
