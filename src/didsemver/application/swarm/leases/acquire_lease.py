from __future__ import annotations

from pathlib import Path
from typing import Any

from didsemver.adapters.config import load_config
from didsemver.application.swarm.leases.norm_rel import _norm_rel
from didsemver.application.swarm.leases.with_leases import _with_leases


def acquire_lease(
    project_root: Path,
    file_path: str,
    session_id: str,
    pid: int | None = None,
    ttl_s: int | None = None,
) -> tuple[bool, str]:
    rel = _norm_rel(project_root, file_path)
    eff_ttl = ttl_s if ttl_s is not None else load_config(project_root).swarm.lease_ttl_s

    def _op(leases: dict[str, dict[str, Any]], now: float) -> tuple[bool, str]:
        cur = leases.get(rel)
        if cur and cur.get("session_id") != session_id:
            cur_sid, cur_pid = cur.get("session_id"), cur.get("pid")
            return False, f"File `{rel}` locked by active session `{cur_sid}` (pid={cur_pid})"
        leases[rel] = {"session_id": session_id, "pid": pid, "acquired_at": now, "expires_at": now + eff_ttl}
        return True, f"Lease acquired for `{rel}`"

    return _with_leases(project_root, _op)
