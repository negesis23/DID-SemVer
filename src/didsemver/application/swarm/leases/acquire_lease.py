from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from didsemver.adapters.config import load_config
from didsemver.application.swarm.leases.norm_rel import _norm_rel
from didsemver.application.swarm.leases.with_leases import _with_leases


def acquire_lease(
    project_root: Path,
    file_path: str,
    session_id: str,
    pid: Optional[int] = None,
    ttl_s: Optional[int] = None,
) -> Tuple[bool, str]:
    rel = _norm_rel(project_root, file_path)
    eff_ttl = ttl_s if ttl_s is not None else load_config(project_root).swarm.lease_ttl_s

    def _op(leases: Dict[str, Dict[str, Any]], now: float) -> Tuple[bool, str]:
        cur = leases.get(rel)
        if cur and cur.get("session_id") != session_id:
            return False, f"File `{rel}` locked by active session `{cur.get('session_id')}` (pid={cur.get('pid')})"
        leases[rel] = {"session_id": session_id, "pid": pid, "acquired_at": now, "expires_at": now + eff_ttl}
        return True, f"Lease acquired for `{rel}`"

    return _with_leases(project_root, _op)
