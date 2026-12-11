from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class ProfileSpec(BaseModel):
    model_config = ConfigDict(extra="ignore")
    required_files: list[str] = Field(default_factory=list)
    contract_file: str = "CONTRACT.md"
    extra_invariants: list[str] = Field(default_factory=list)
