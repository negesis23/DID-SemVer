from __future__ import annotations

from pathlib import Path


def _receipts_dir(project_root: Path) -> Path:
    d = project_root / ".agent-gov" / "SUBAGENT_RECEIPTS"
    d.mkdir(parents=True, exist_ok=True)
    return d
