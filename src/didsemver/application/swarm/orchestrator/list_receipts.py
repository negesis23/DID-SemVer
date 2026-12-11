from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from didsemver.application.swarm.orchestrator.receipts_dir import _receipts_dir


def list_receipts(project_root: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for p in sorted(_receipts_dir(project_root).glob("SUB-*.json")):
        try:
            out.append(json.loads(p.read_text(encoding="utf-8")))
        except json.JSONDecodeError:
            continue
    return out
