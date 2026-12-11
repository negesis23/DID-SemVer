from __future__ import annotations

import fcntl
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

from didsemver.adapters.config import load_config
from didsemver.adapters.telemetry.ledger import scrub_secrets
from didsemver.adapters.telemetry.swarm_log.clean_text import _clean_text
from didsemver.adapters.telemetry.swarm_log.swarm_log_constants import _CONSOLE_LOCK


def log_swarm_event(
    project_root: Path,
    phase: str,
    subagent_id: str,
    feature: str,
    role: str,
    message: str,
    duration_ms: Optional[int] = None,
    meta: Optional[Dict[str, Any]] = None,
    console: bool = True,
) -> Dict[str, Any]:
    ts = datetime.now(timezone.utc).isoformat()
    cleaned = scrub_secrets(_clean_text(message), project_root=project_root)
    entry: Dict[str, Any] = {
        "timestamp": ts,
        "phase": phase,
        "subagent_id": subagent_id,
        "feature": feature,
        "role": role,
        "message": cleaned,
    }
    if duration_ms is not None:
        entry["duration_ms"] = duration_ms
    if meta:
        entry["meta"] = json.loads(scrub_secrets(json.dumps(meta), project_root=project_root))

    log_path = project_root / ".agent-gov" / "SWARM_LOG.jsonl"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "a", encoding="utf-8") as fh:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        try:
            fh.write(json.dumps(entry) + "\n")
        finally:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)

    if console:
        console_max = load_config(project_root).swarm.console_max_chars
        dur = f" ({duration_ms}ms)" if duration_ms is not None else ""
        one_line = " ".join(cleaned.splitlines()).strip()
        if len(one_line) > console_max:
            one_line = one_line[: max(3, console_max - 3)] + "..."
        with _CONSOLE_LOCK:
            sys.stderr.write(f"[SWARM][{phase:<9}] {subagent_id} | {feature}/{role}{dur} -> {one_line}\n")
            sys.stderr.flush()
    return entry
