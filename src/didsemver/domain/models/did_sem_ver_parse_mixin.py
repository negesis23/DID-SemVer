from __future__ import annotations

import re
from typing import TYPE_CHECKING

from didsemver.domain.models.stage import Stage

if TYPE_CHECKING:
    from didsemver.domain.models.did_sem_ver import DidSemVer


class DidSemVerParseMixin:
    """Behaviour mixin: `DidSemVer.parse`."""

    @classmethod
    def parse(cls: type[DidSemVer], raw: str) -> DidSemVer:  # type: ignore[misc]
        pat = re.compile(
            r"^(0x0[0-5]-[A-Z]{3})\.(\d+)-(\d+)\.(\d+)\.(\d+)\.(\d+)\.(\d+)"
            r"\+([a-z]+)(!)?@\[K1:([^|\]]*)\|K2:([^|\]]*)\|K3:([^|\]]*)\|"
            r"TSK:([^|\]]*)\|ISS:([^|\]]*)\|GIT:([^\]]*)\]~([0-9a-fA-F]{8})$"
        )
        m = pat.match(raw.strip())
        if not m:
            raise ValueError(f"Invalid DID-SemVer vector: {raw}")
        def sp(v: str) -> list[str]:
            return [x for x in v.split(",") if x and x != "NONE"]
        return cls(
            stage=Stage.from_code(m.group(1)),
            epoch=int(m.group(2)),
            k1_kernel=int(m.group(3)),
            k2_invariant=int(m.group(4)),
            k3_major=int(m.group(5)), k3_minor=int(m.group(6)), k3_patch=int(m.group(7)),
            semantic_label=m.group(8), breaking=bool(m.group(9)),
            k1_citations=sp(m.group(10)), k2_citations=sp(m.group(11)), k3_citations=sp(m.group(12)),
            tsk_citations=sp(m.group(13)),
            iss_citations=sp(m.group(14)),
            git_citations=sp(m.group(15)),
            ast_proof=m.group(16).lower(),
        )
