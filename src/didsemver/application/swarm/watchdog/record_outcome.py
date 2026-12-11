from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from didsemver.adapters.config import load_config
from didsemver.application.swarm.watchdog.with_state import _with_state


def record_outcome(
    project_root: Path,
    feature: str,
    role: str,
    status: str,
    summary: str,
    max_repeats: Optional[int] = None,
) -> Tuple[bool, int]:
    key = f"{feature}:{role}"
    eff_max = max_repeats if max_repeats is not None else load_config(project_root).swarm.watchdog_max_failures
    norm_sum = re.sub(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})?", "<TS>", summary.strip())
    norm_sum = re.sub(r":\d+\b", ":<LN>", norm_sum)
    sig = hashlib.sha256(norm_sum.encode("utf-8")).hexdigest()[:12]

    def _op(data: Dict[str, Any]) -> Tuple[bool, int]:
        if status == "COMPLETED":
            data.pop(key, None)
            return False, 0
        cur = data.get(key) or {}
        count = int(cur.get("repeat_count", 0)) + 1 if cur.get("last_sig") == sig else 1
        data[key] = {
            "last_sig": sig,
            "repeat_count": count,
            "last_status": status,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        return count >= eff_max, count

    return _with_state(project_root, _op)
