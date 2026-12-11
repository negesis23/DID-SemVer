from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, Field

from didsemver.adapters.config import GovConfig
from didsemver.domain.models import ExecEvidence, RuleNode, Stage, Violation


class GateContext(BaseModel):
    model_config = {"arbitrary_types_allowed": True}
    root: Path
    cfg: GovConfig
    rules: dict[str, RuleNode]
    features: list[str]
    target_stage: Stage = Stage.DRF
    source_merkle: str = ""
    merkle_root: str = ""
    manifest_state: str = "absent"  # absent | valid | tampered
    spec_violations: list[Violation] = Field(default_factory=list)
    evidence: list[ExecEvidence] = Field(default_factory=list)
