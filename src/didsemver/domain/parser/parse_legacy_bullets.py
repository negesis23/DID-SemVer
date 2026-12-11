from __future__ import annotations

import re
from typing import Any, Dict, List


def _parse_legacy_bullets(block_lines: List[str]) -> Dict[str, Any]:
    attrs: Dict[str, str] = {}
    for line in block_lines:
        am = re.match(r"^\s*[-*]\s+\*\*([A-Z0-9_]+)\*\*:\s*(.+)$", line)
        if am:
            attrs[am.group(1)] = am.group(2).strip()
    if not attrs:
        return {}
    csv = lambda k: [x.strip().strip("`") for x in attrs.get(k, "").split(",") if x.strip().strip("`")]
    return {
        "target": attrs.get("TARGET", ""),
        "constraint": attrs.get("CONSTRAINT", ""),
        "verification": attrs.get("VERIFICATION", ""),
        "citation_tag": attrs.get("CITATION_TAG", ""),
        "impl": {"files": csv("IMPL_FILES"), "tests": csv("IMPL_TESTS"), "symbols": csv("IMPL_SYMBOLS")},
        "verify": {"cmd": attrs.get("VERIFY_CMD", "").strip("`")},
    }
