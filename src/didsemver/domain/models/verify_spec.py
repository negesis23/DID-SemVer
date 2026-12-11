from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class VerifySpec(BaseModel):
    model_config = ConfigDict(extra="ignore")
    cmd: str = ""
    timeout_s: int | None = None
