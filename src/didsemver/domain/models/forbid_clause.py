from __future__ import annotations

from typing import List

from pydantic import BaseModel, ConfigDict, Field


class ForbidClause(BaseModel):
    model_config = ConfigDict(extra="ignore")
    kind: str = "pattern"  # pattern | call | secrets | term
    scope: str = "all"     # all | spec | source
    paths: List[str] = Field(default_factory=list)
    files: List[str] = Field(default_factory=list)
    exclude_paths: List[str] = Field(default_factory=list)
    values: List[str] = Field(default_factory=list)
    pattern: str = ""
    message: str = "Forbidden pattern or primitive detected"

    @property
    def effective_paths(self) -> List[str]:
        return [*self.paths, *self.files]
