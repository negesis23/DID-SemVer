from __future__ import annotations

import json
from pathlib import Path


def _load_feature_meta(root: Path) -> dict[str, dict]:
    p = root / ".agent-gov" / "features.json"
    if not p.is_file():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}
