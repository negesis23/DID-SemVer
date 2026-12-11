from __future__ import annotations

from pathlib import Path
from typing import Dict, List

from pydantic import BaseModel, Field

from didsemver.adapters.config import GovConfig
from didsemver.domain.models import ExecEvidence, RuleNode, Stage, Violation


class GateContext(BaseModel):
    model_config = {"arbitrary_types_allowed": True}
    root: Path
    cfg: GovConfig
    rules: Dict[str, RuleNode]
    features: List[str]
    target_stage: Stage = Stage.DRF
    source_merkle: str = ""
    merkle_root: str = ""
    manifest_state: str = "absent"  # absent | valid | tampered
    spec_violations: List[Violation] = Field(default_factory=list)
    evidence: List[ExecEvidence] = Field(default_factory=list)
