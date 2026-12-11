from __future__ import annotations

from typing import Any


def _req(args: dict[str, Any], *keys: str) -> str:
    for k in keys:
        val = args.get(k)
        if val is not None and str(val).strip():
            return str(val).strip()
    raise ValueError(f"Missing required parameter: expected one of {list(keys)}")
