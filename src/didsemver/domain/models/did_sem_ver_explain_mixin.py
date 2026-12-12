from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from didsemver.domain.models.did_sem_ver import DidSemVer
    from didsemver.domain.models.governance_snapshot import GovernanceSnapshot


class DidSemVerExplainMixin:
    def explain(  # type: ignore[misc]
        self: DidSemVer,
        snap: GovernanceSnapshot | None = None,
        project_root: Path | None = None,
        lang: str | None = None,
        mode: str | None = None,
    ) -> str:
        from didsemver.domain.narrator import narrate_version

        return narrate_version(
            self, snap=snap, project_root=project_root, lang=lang, mode=mode,
        )
