from __future__ import annotations

from typing import List

from didsemver.domain.conventional.parse_conventional_commit import parse_conventional_commit


def compute_semver_bump_from_commits(messages: List[str]) -> str:
    """Return 'MAJOR', 'MINOR', 'PATCH', or 'NONE' from a list of commit messages."""
    bump = "NONE"
    for msg in messages:
        c = parse_conventional_commit(msg)
        if not c.valid:
            continue
        if c.breaking:
            return "MAJOR"
        if c.type == "feat" and bump != "MAJOR":
            bump = "MINOR"
        elif c.type in ("fix", "sec", "perf", "refactor", "revert") and bump == "NONE":
            bump = "PATCH"
    return bump
