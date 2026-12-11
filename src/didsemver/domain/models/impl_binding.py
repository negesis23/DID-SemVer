from __future__ import annotations

from typing import List

from pydantic import BaseModel, ConfigDict, Field


class ImplBinding(BaseModel):
    model_config = ConfigDict(extra="ignore")
    files: List[str] = Field(default_factory=list)
    tests: List[str] = Field(default_factory=list)
    symbols: List[str] = Field(default_factory=list)
