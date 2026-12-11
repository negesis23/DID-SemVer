from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict


class VerifySpec(BaseModel):
    model_config = ConfigDict(extra="ignore")
    cmd: str = ""
    timeout_s: Optional[int] = None
