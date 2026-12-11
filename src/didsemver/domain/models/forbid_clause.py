from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class ForbidClause(BaseModel):
    model_config = ConfigDict(extra="ignore")
    kind: str = "pattern"  # pattern | call | secrets | term
    scope: str = "all"     # all | spec | source
    paths: list[str] = Field(default_factory=list)
    files: list[str] = Field(default_factory=list)
    exclude_paths: list[str] = Field(default_factory=list)
    values: list[str] = Field(default_factory=list)
    pattern: str = ""
    message: str = "Forbidden pattern or primitive detected"

    @property
    def effective_paths(self) -> list[str]:
        return [*self.paths, *self.files]
