from __future__ import annotations

import hashlib
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from didsemver.domain.models.did_sem_ver import DidSemVer


class DidSemVerGovDigestMixin:
    """Behaviour mixin: `DidSemVer.gov_digest`."""

    def gov_digest(self: DidSemVer) -> str:  # type: ignore[misc]
        return hashlib.sha256(self.format().encode("utf-8")).hexdigest()[:6]
