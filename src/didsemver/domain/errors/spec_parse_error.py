from __future__ import annotations

from didsemver.domain.errors.did_sem_ver_error import DidSemVerError


class SpecParseError(DidSemVerError):
    """Raised on malformed YAML frontmatter or didsemver rule block."""
