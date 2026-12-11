from __future__ import annotations

import re
from typing import Any


def _parse_legacy_bullets(block_lines: list[str]) -> dict[str, Any]:
    attrs: dict[str, str] = {}
    for line in block_lines:
        am = re.match(r"^\s*[-*]\s+\*\*([A-Z0-9_]+)\*\*:\s*(.+)$", line)
        if am:
            attrs[am.group(1)] = am.group(2).strip()
    if not attrs:
        return {}
    def csv(k: str) -> list[str]:
        return [x.strip().strip("`") for x in attrs.get(k, "").split(",") if x.strip().strip("`")]
    return {
        "target": attrs.get("TARGET", ""),
        "constraint": attrs.get("CONSTRAINT", ""),
        "verification": attrs.get("VERIFICATION", ""),
        "citation_tag": attrs.get("CITATION_TAG", ""),
        "impl": {"files": csv("IMPL_FILES"), "tests": csv("IMPL_TESTS"), "symbols": csv("IMPL_SYMBOLS")},
        "verify": {"cmd": attrs.get("VERIFY_CMD", "").strip("`")},
    }
