from __future__ import annotations

from pathlib import Path
from typing import Any

from didsemver.application.swarm.watchdog.with_state import _with_state


def read_watchdog_state(project_root: Path) -> dict[str, Any]:
    return _with_state(project_root, lambda data: dict(data))
