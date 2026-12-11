from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from didsemver.adapters.config import load_config


def tail_telemetry(project_root: Path, limit: Optional[int] = None) -> List[Dict[str, Any]]:
    eff_limit = limit if limit is not None else load_config(project_root).telemetry.tail_limit
    p = project_root / ".agent-gov" / "TELEMETRY_LEDGER.jsonl"
    if not p.is_file():
        return []
    lines = [l for l in p.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()]
    out: List[Dict[str, Any]] = []
    for l in lines[-eff_limit:]:
        try:
            out.append(json.loads(l))
        except json.JSONDecodeError:
            continue
    return out
