from __future__ import annotations

from pathlib import Path


def _state_path(project_root: Path) -> Path:
    p = project_root / ".agent-gov" / "WATCHDOG_STATE.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    return p
