from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from didsemver.domain.models.governance_snapshot import GovernanceSnapshot


class DidSemVerExplainMixin:
    def explain(
        self,
        snap: Optional[GovernanceSnapshot] = None,
        project_root: Optional[Path] = None,
        lang: Optional[str] = None,
        mode: Optional[str] = None,
    ) -> str:
        from didsemver.domain.narrator import narrate_version

        return narrate_version(self, snap=snap, project_root=project_root, lang=lang, mode=mode)  # type: ignore[arg-type]
