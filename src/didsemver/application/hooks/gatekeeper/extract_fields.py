from __future__ import annotations

from typing import Any


def _extract_fields(payload: dict[str, Any]) -> tuple[str, str, str]:
    raw_ti = payload.get("tool_input")
    ti: dict[str, Any] = raw_ti if isinstance(raw_ti, dict) else {}
    fpath = str(ti.get("file_path") or ti.get("path") or payload.get("file_path") or "")
    cmd = str(ti.get("command") or payload.get("command") or "")
    content = str(
        ti.get("content") or ti.get("new_string") or ti.get("new_str") or payload.get("content") or ""
    )
    return fpath, cmd, content
