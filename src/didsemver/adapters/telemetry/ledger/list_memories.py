from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from didsemver.adapters.config import load_config


def list_memories(project_root: Path, limit: Optional[int] = None) -> List[Dict[str, Any]]:
    eff_limit = limit if limit is not None else load_config(project_root).telemetry.memory_list_limit
    vdir = project_root / ".agent-gov" / "MEMORY_VAULT"
    if not vdir.is_dir():
        return []
    out: List[Dict[str, Any]] = []
    for p in sorted(vdir.glob("MEM-*.json"))[-eff_limit:]:
        try:
            out.append(json.loads(p.read_text(encoding="utf-8")))
        except json.JSONDecodeError:
            continue
    return out
