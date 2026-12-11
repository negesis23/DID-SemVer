from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from didsemver.adapters.telemetry.ledger.ledger_constants import _SAFE_SID_RE
from didsemver.adapters.telemetry.ledger.scrub_secrets import scrub_secrets


def capture_memory(
    project_root: Path,
    semver: str,
    agent_cli: str,
    scope: str,
    summary: str,
    payload: dict[str, Any],
    snapshot_id: str | None = None,
) -> dict[str, Any]:
    vdir = project_root / ".agent-gov" / "MEMORY_VAULT"
    vdir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(UTC).isoformat()
    raw_sid = snapshot_id or f"MEM-{hashlib.sha256(f'{ts}:{scope}:{summary}'.encode()).hexdigest()[:10]}"
    sid = _SAFE_SID_RE.sub(
        "_", Path(raw_sid).name,
    ).strip("._") or f"MEM-{hashlib.sha256(ts.encode()).hexdigest()[:10]}"
    safe_payload = json.loads(scrub_secrets(json.dumps(payload), project_root=project_root))
    data = {
        "snapshot_id": sid,
        "timestamp": ts,
        "semver": semver,
        "agent_cli": agent_cli,
        "scope": scope,
        "summary": scrub_secrets(summary, project_root=project_root),
        "payload": safe_payload,
    }
    (vdir / f"{sid}.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return data
