from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

from didsemver.adapters.telemetry.ledger.append_jsonl import _append_jsonl
from didsemver.adapters.telemetry.ledger.scrub_secrets import scrub_secrets


def record_telemetry(project_root: Path, event_type: str, agent_cli: str, details: Optional[Dict[str, Any]] = None, semver: str = "") -> Dict[str, Any]:
    ts = datetime.now(timezone.utc).isoformat()
    safe_details = json.loads(scrub_secrets(json.dumps(details or {}), project_root=project_root))
    eid = f"EVT-{hashlib.sha256(f'{ts}:{event_type}:{agent_cli}'.encode()).hexdigest()[:10]}"
    entry = {"event_id": eid, "timestamp": ts, "event_type": event_type, "agent_cli": agent_cli, "semver": semver, "details": safe_details}
    _append_jsonl(project_root / ".agent-gov" / "TELEMETRY_LEDGER.jsonl", entry)
    return entry
