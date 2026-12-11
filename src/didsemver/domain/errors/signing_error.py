from __future__ import annotations

from didsemver.domain.errors.did_sem_ver_error import DidSemVerError


class SigningError(DidSemVerError):
    """Raised on missing/invalid Ed25519 signing keys or signatures."""
