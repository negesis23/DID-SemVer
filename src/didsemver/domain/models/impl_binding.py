from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class ImplBinding(BaseModel):
    model_config = ConfigDict(extra="ignore")
    files: list[str] = Field(default_factory=list)
    tests: list[str] = Field(default_factory=list)
    symbols: list[str] = Field(default_factory=list)
