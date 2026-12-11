from __future__ import annotations

import json
from pathlib import Path
from typing import Dict


def _load_feature_meta(root: Path) -> Dict[str, dict]:
    p = root / ".agent-gov" / "features.json"
    if not p.is_file():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}
