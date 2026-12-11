from __future__ import annotations

from pathlib import Path
from typing import Any

from didsemver.application.swarm.leases.with_leases import _with_leases


def sweep_and_list_leases(project_root: Path) -> list[dict[str, Any]]:
    def _op(leases: dict[str, dict[str, Any]], _now: float) -> list[dict[str, Any]]:
        return [{"file": k, **v} for k, v in sorted(leases.items())]

    return _with_leases(project_root, _op)
