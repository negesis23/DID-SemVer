from __future__ import annotations

from typing import List

from pydantic import BaseModel, ConfigDict, Field


class ProfileSpec(BaseModel):
    model_config = ConfigDict(extra="ignore")
    required_files: List[str] = Field(default_factory=list)
    contract_file: str = "CONTRACT.md"
    extra_invariants: List[str] = Field(default_factory=list)
