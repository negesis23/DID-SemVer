from __future__ import annotations

from typing import List

from pydantic import BaseModel, ConfigDict, Field


class RequireClause(BaseModel):
    model_config = ConfigDict(extra="ignore")
    when_term: str = ""
    then_term: str = ""
    files: List[str] = Field(default_factory=list)
    paths: List[str] = Field(default_factory=list)
    message: str = ""
