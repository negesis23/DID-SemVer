from __future__ import annotations


def _is_safe_git_arg(val: str) -> bool:
    return bool(val) and not val.startswith("-") and ".." not in val and "\x00" not in val
