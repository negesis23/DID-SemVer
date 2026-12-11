from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

from didsemver.application.swarm.watchdog.with_state import _with_state


def read_watchdog_state(project_root: Path) -> Dict[str, Any]:
    return _with_state(project_root, lambda data: dict(data))
