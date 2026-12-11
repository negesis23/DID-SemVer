from __future__ import annotations

from typing import Any


def _opt(args: dict[str, Any], *keys: str) -> str | None:
    for k in keys:
        val = args.get(k)
        if val is not None and str(val).strip():
            return str(val).strip()
    return None
