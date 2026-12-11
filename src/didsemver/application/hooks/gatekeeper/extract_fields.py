from __future__ import annotations

from typing import Any


def _extract_fields(payload: dict[str, Any]) -> tuple[str, str, str]:
    ti = payload.get("tool_input") if isinstance(payload.get("tool_input"), dict) else {}
    fpath = str(ti.get("file_path") or ti.get("path") or payload.get("file_path") or "")
    cmd = str(ti.get("command") or payload.get("command") or "")
    content = str(
        ti.get("content") or ti.get("new_string") or ti.get("new_str") or payload.get("content") or ""
    )
    return fpath, cmd, content
