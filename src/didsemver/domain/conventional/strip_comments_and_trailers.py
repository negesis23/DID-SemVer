from __future__ import annotations


def _strip_comments_and_trailers(raw: str) -> list[str]:
    lines = [ln for ln in raw.splitlines() if not ln.lstrip().startswith("#")]
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return lines
