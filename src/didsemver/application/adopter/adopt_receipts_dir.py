from __future__ import annotations

from pathlib import Path


def _adopt_receipts_dir(project_root: Path) -> Path:
    d = project_root / ".agent-gov" / "SUBAGENT_RECEIPTS" / "ADOPT"
    d.mkdir(parents=True, exist_ok=True)
    return d
