from __future__ import annotations

from typing import Dict

from pydantic import BaseModel, Field


class ConventionalCommit(BaseModel):
    raw: str
    valid: bool = False
    type: str = ""
    scope: str = ""
    breaking: bool = False
    description: str = ""
    body: str = ""
    footers: Dict[str, str] = Field(default_factory=dict)
    error: str = ""
