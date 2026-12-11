from __future__ import annotations

from pathlib import Path
from typing import Optional

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.domain.models import GovernanceSnapshot, Stage


def validate_governance(project_root: Path, target_stage: Optional[Stage] = None) -> GovernanceSnapshot:
    """Strictly read-only gatekeeper evaluation (never mutates MANIFEST.lock, LEDGER, or version)."""
    return scan_governance(project_root, target_stage=target_stage)
