from __future__ import annotations

import json
from pathlib import Path
from typing import Dict

from didsemver.application.generator.features_json_path import _features_json_path


def _save_features_meta(project_root: Path, data: Dict[str, dict]) -> None:
    p = _features_json_path(project_root)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
