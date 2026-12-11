from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from didsemver.domain.models.severity import Severity


class Violation(BaseModel):
    model_config = ConfigDict(extra="ignore")
    code: str
    severity: Severity = Severity.BLOCKER
    rule_id: str = ""
    source_file: str = ""
    line_no: int = 1
    message: str
    gate: str = "0x00-DRF"
