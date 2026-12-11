from __future__ import annotations

import fcntl
import json
from pathlib import Path
from typing import Any, Dict

from didsemver.application.swarm.watchdog.state_path import _state_path


def _with_state(project_root: Path, fn) -> Any:
    sp = _state_path(project_root)
    with open(sp, "a+", encoding="utf-8") as fh:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        try:
            fh.seek(0)
            raw = fh.read().strip()
            try:
                data: Dict[str, Any] = json.loads(raw) if raw else {}
            except json.JSONDecodeError:
                data = {}
            res = fn(data)
            fh.seek(0)
            fh.truncate()
            fh.write(json.dumps(data, indent=2, sort_keys=True) + "\n")
            return res
        finally:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
