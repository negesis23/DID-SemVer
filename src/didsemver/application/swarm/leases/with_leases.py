from __future__ import annotations

import fcntl
import json
import time
from pathlib import Path
from typing import Any, Dict

from didsemver.application.swarm.leases.leases_path import _leases_path
from didsemver.application.swarm.leases.pid_alive import _pid_alive


def _with_leases(project_root: Path, fn) -> Any:
    lp = _leases_path(project_root)
    with open(lp, "a+", encoding="utf-8") as fh:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        try:
            fh.seek(0)
            raw = fh.read().strip()
            try:
                data: Dict[str, Dict[str, Any]] = json.loads(raw) if raw else {}
            except json.JSONDecodeError:
                data = {}
            now = time.time()
            # Auto-sweep expired or dead-PID leases
            cleaned = {
                k: v for k, v in data.items()
                if float(v.get("expires_at", 0)) > now and _pid_alive(v.get("pid"))
            }
            res = fn(cleaned, now)
            fh.seek(0)
            fh.truncate()
            fh.write(json.dumps(cleaned, indent=2, sort_keys=True) + "\n")
            return res
        finally:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
