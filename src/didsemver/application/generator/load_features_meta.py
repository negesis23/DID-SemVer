from __future__ import annotations

import json
from pathlib import Path
from typing import Dict

from didsemver.application.generator.features_json_path import _features_json_path


def _load_features_meta(project_root: Path) -> Dict[str, dict]:
    p = _features_json_path(project_root)
    if not p.is_file():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}
