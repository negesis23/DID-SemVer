from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class RequireClause(BaseModel):
    model_config = ConfigDict(extra="ignore")
    when_term: str = ""
    then_term: str = ""
    files: list[str] = Field(default_factory=list)
    paths: list[str] = Field(default_factory=list)
    message: str = ""
