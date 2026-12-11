from __future__ import annotations

from didsemver.domain.models.stage import Stage


class DidSemVerShortFormatMixin:
    """Behaviour mixin: `DidSemVer.short_format`."""

    def short_format(self) -> str:
        smap = {
            Stage.DRF: "draft", Stage.PRT: "proto", Stage.ALP: "alpha", Stage.BET: "beta", Stage.RCD: "rc",
            Stage.PRD: "",
        }
        pre, digest = smap[self.stage], self.gov_digest()
        base = f"{self.k3_major}.{self.k3_minor}.{self.k3_patch}"
        return f"{base}-{pre}.{digest}" if pre else f"{base}+{digest}"
