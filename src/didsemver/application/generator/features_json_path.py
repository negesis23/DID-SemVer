from __future__ import annotations

from pathlib import Path


def _features_json_path(project_root: Path) -> Path:
    return project_root / ".agent-gov" / "features.json"
