from __future__ import annotations

from didsemver.domain.errors.did_sem_ver_error import DidSemVerError


class SecurityVeto(DidSemVerError):
    """Raised on path traversal, untrusted runner, or disallowed command."""
