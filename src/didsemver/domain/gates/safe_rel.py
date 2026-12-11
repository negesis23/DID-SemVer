from __future__ import annotations

from pathlib import Path


def _safe_rel(root: Path, rel: str) -> Path | None:
    if "\x00" in rel:
        return None
    raw = root / rel
    if raw.is_symlink():
        return None
    p = raw.resolve()
    try:
        p.relative_to(root.resolve())
        return p
    except ValueError:
        return None
