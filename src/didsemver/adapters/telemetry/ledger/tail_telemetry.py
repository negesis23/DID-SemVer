from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from didsemver.adapters.config import load_config


def tail_telemetry(project_root: Path, limit: int | None = None) -> list[dict[str, Any]]:
    eff_limit = limit if limit is not None else load_config(project_root).telemetry.tail_limit
    p = project_root / ".agent-gov" / "TELEMETRY_LEDGER.jsonl"
    if not p.is_file():
        return []
    lines = [ln for ln in p.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip()]
    out: list[dict[str, Any]] = []
    for ln in lines[-eff_limit:]:
        try:
            out.append(json.loads(ln))
        except json.JSONDecodeError:
            continue
    return out
