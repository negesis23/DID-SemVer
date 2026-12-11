from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import List


def verify_chain(project_root: Path) -> List[str]:
    lp = project_root / ".agent-gov" / "LEDGER.jsonl"
    if not lp.is_file():
        return []
    problems: List[str] = []
    expected_prev = "0" * 64
    for idx, line in enumerate(lp.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            problems.append(f"line {idx}: invalid JSON ({exc})")
            break
        if obj.get("prev_hash") != expected_prev:
            problems.append(f"line {idx}: prev_hash mismatch (tampered history)")
        recorded = obj.pop("entry_hash", "")
        computed = hashlib.sha256(json.dumps(obj, sort_keys=True).encode("utf-8")).hexdigest()
        if recorded != computed:
            problems.append(f"line {idx}: entry_hash mismatch (tampered entry)")
        expected_prev = recorded
    return problems
