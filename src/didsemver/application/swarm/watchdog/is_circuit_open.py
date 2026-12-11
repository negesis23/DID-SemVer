from __future__ import annotations

from pathlib import Path
from typing import Any

from didsemver.adapters.config import load_config
from didsemver.application.swarm.watchdog.with_state import _with_state


def is_circuit_open(
    project_root: Path,
    feature: str,
    role: str,
    max_repeats: int | None = None,
) -> tuple[bool, str]:
    key = f"{feature}:{role}"
    eff_max = (
        max_repeats if max_repeats is not None else load_config(project_root).swarm.watchdog_max_failures
    )

    def _op(data: dict[str, Any]) -> tuple[bool, str]:
        entry = data.get(key) or {}
        count = int(entry.get("repeat_count", 0))
        if count >= eff_max:
            return True, (
                f"Circuit Breaker OPEN for `{key}` ({count} identical failures; "
                "run `watchdog reset` after fixing root cause)"
            )
        return False, ""

    return _with_state(project_root, _op)
