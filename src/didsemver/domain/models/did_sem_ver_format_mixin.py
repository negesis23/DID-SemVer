from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from didsemver.domain.models.did_sem_ver import DidSemVer


class DidSemVerFormatMixin:
    """Behaviour mixin: `DidSemVer.format`."""

    def format(self: DidSemVer) -> str:  # type: ignore[misc]
        def c(xs: list[str]) -> str:
            return ",".join(xs) or "NONE"
        bang = "!" if self.breaking else ""
        return (
            f"{self.stage.value}.{self.epoch}-{self.k1_kernel}.{self.k2_invariant}."
            f"{self.k3_major}.{self.k3_minor}.{self.k3_patch}+{self.semantic_label}{bang}@"
            f"[K1:{c(self.k1_citations)}|K2:{c(self.k2_citations)}|K3:{c(self.k3_citations)}|"
            f"TSK:{c(self.tsk_citations)}|ISS:{c(self.iss_citations)}|GIT:{c(self.git_citations)}]"
            f"~{self.ast_proof[:8]}"
        )
