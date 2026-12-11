from __future__ import annotations

import fnmatch
from pathlib import Path


def _match_globs(rel_posix: str, patterns: list[str]) -> bool:
    name = Path(rel_posix).name
    for g in patterns:
        if fnmatch.fnmatch(
            rel_posix, g,
        ) or fnmatch.fnmatch(rel_posix, g.replace("**/", "")) or fnmatch.fnmatch(name, g):
            return True
    return False
