from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from didsemver.application.swarm.leases.with_leases import _with_leases


def sweep_and_list_leases(project_root: Path) -> List[Dict[str, Any]]:
    def _op(leases: Dict[str, Dict[str, Any]], _now: float) -> List[Dict[str, Any]]:
        return [{"file": k, **v} for k, v in sorted(leases.items())]

    return _with_leases(project_root, _op)
