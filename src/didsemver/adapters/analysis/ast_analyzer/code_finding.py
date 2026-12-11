from __future__ import annotations

from pydantic import BaseModel


class CodeFinding(BaseModel):
    code: str
    line: int = 1
    message: str
