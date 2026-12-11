from __future__ import annotations

from pathlib import Path


def trust_dir(project_root: Path) -> Path:
    return project_root / ".agent-gov" / "trust"
