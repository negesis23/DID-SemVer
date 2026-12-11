from __future__ import annotations

import hashlib


class DidSemVerGovDigestMixin:
    """Behaviour mixin: `DidSemVer.gov_digest`."""

    def gov_digest(self) -> str:
        return hashlib.sha256(self.format().encode("utf-8")).hexdigest()[:6]
