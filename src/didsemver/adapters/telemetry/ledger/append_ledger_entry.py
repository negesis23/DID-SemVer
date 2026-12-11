from __future__ import annotations

import fcntl
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def append_ledger_entry(
    project_root: Path,
    short_version: str,
    vector: str,
    merkle_root: str,
    stage: str,
) -> dict[str, Any]:
    lp = project_root / ".agent-gov" / "LEDGER.jsonl"
    lp.parent.mkdir(parents=True, exist_ok=True)
    with open(lp, "a+", encoding="utf-8") as fh:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        try:
            fh.seek(0)
            lines = [ln for ln in fh.read().splitlines() if ln.strip()]
            prev_hash = "0" * 64
            if lines:
                try:
                    prev_hash = json.loads(lines[-1]).get("entry_hash", prev_hash)
                except json.JSONDecodeError:
                    prev_hash = "0" * 64
            body = {
                "timestamp": datetime.now(UTC).isoformat(),
                "short_version": short_version,
                "vector": vector,
                "merkle_root": merkle_root,
                "stage": stage,
                "prev_hash": prev_hash,
            }
            entry_hash = hashlib.sha256(json.dumps(body, sort_keys=True).encode("utf-8")).hexdigest()
            body["entry_hash"] = entry_hash
            fh.seek(0, 2)
            fh.write(json.dumps(body, sort_keys=True) + "\n")
            return body
        finally:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
