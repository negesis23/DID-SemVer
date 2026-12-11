from __future__ import annotations

from didsemver.domain.errors.did_sem_ver_error import DidSemVerError


class GateBlockedError(DidSemVerError):
    """Raised when a strict stage-gate check fails."""
