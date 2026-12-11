from __future__ import annotations

from typing import Dict, List

from pydantic import BaseModel, ConfigDict, Field

from didsemver.domain.models.did_sem_ver import DidSemVer
from didsemver.domain.models.exec_evidence import ExecEvidence
from didsemver.domain.models.rule_node import RuleNode
from didsemver.domain.models.violation import Violation


class GovernanceSnapshot(BaseModel):
    model_config = ConfigDict(extra="ignore")
    root_dir: str
    version: DidSemVer
    profile: str = "generic"
    rules: Dict[str, RuleNode] = Field(default_factory=dict)
    violations: List[Violation] = Field(default_factory=list)
    features: List[str] = Field(default_factory=list)
    merkle_root: str = ""
    source_merkle: str = ""
    evidence: List[ExecEvidence] = Field(default_factory=list)
    manifest_state: str = "absent"
    gatekeeper_passed: bool = True
    gatekeeper_reason: str = "All active gates satisfied"
