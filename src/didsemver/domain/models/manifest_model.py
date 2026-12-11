from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from didsemver.domain.models.exec_evidence import ExecEvidence


class ManifestModel(BaseModel):
    model_config = ConfigDict(extra="ignore")
    short_version: str
    gov_digest: str
    version: str
    human_summary: str = ""
    profile: str
    stage: str
    merkle_root: str
    source_merkle: str
    updated_at: str
    rules_count: int
    features: list[str] = Field(default_factory=list)
    rule_hashes: dict[str, str] = Field(default_factory=dict)
    evidence: list[ExecEvidence] = Field(default_factory=list)
    key_id: str = ""
    signature: str = ""
