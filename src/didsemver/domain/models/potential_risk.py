from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class PotentialRisk(BaseModel):
    model_config = ConfigDict(extra="ignore")
    level: str = "LOW"  # LOW | MEDIUM | HIGH | CRITICAL
    summary: str = ""
    mitigation: str = ""
