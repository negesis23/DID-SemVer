from __future__ import annotations

from pathlib import Path
from typing import Any

from didsemver.application.swarm.leases.norm_rel import _norm_rel
from didsemver.application.swarm.leases.with_leases import _with_leases


def release_lease(project_root: Path, file_path: str, session_id: str) -> bool:
    rel = _norm_rel(project_root, file_path)

    def _op(leases: dict[str, dict[str, Any]], _now: float) -> bool:
        cur = leases.get(rel)
        if cur and cur.get("session_id") == session_id:
            del leases[rel]
            return True
        return False

    return _with_leases(project_root, _op)
