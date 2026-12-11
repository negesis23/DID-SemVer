from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class ExecEvidence(BaseModel):
    model_config = ConfigDict(extra="ignore")
    cmd: str
    exit_code: int
    duration_ms: int
    output_sha256: str
