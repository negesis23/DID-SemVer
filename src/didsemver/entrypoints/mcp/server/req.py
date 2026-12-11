from __future__ import annotations

from typing import Any, Dict


def _req(args: Dict[str, Any], *keys: str) -> str:
    for k in keys:
        val = args.get(k)
        if val is not None and str(val).strip():
            return str(val).strip()
    raise ValueError(f"Missing required parameter: expected one of {list(keys)}")
