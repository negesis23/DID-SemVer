from __future__ import annotations

from pathlib import Path
from typing import Any

from didsemver.application.swarm.watchdog.with_state import _with_state


def reset_watchdog(project_root: Path, feature: str | None = None) -> int:
    def _op(data: dict[str, Any]) -> int:
        if not feature:
            n = len(data)
            data.clear()
            return n
        keys = [k for k in data if k.startswith(f"{feature}:")]
        for k in keys:
            del data[k]
        return len(keys)

    return _with_state(project_root, _op)
