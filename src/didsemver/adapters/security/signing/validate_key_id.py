from __future__ import annotations

from didsemver.adapters.security.signing.signing_constants import _KEY_ID_RE
from didsemver.domain.errors import SigningError


def _validate_key_id(key_id: str) -> str:
    if not _KEY_ID_RE.match(key_id or ""):
        raise SigningError(f"Invalid key_id format: {key_id!r}")
    return key_id
