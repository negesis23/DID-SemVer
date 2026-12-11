from __future__ import annotations

import re
from pathlib import Path
from typing import Optional, Tuple

from didsemver.domain.conventional.parse_conventional_commit import parse_conventional_commit


def validate_commit_message(message: str, project_root: Optional[Path] = None) -> Tuple[bool, str]:
    stripped = message.strip()
    if re.match(r'^(?:Merge (?:branch|pull request|remote-tracking branch|tag)\b|Revert ")', stripped):
        return True, "Git merge/revert commit allowed"
    parsed = parse_conventional_commit(message, project_root=project_root)
    if not parsed.valid:
        return False, f"Conventional Commit Veto: {parsed.error}"
    return True, f"Valid Conventional Commit ({parsed.type}{'!' if parsed.breaking else ''})"
