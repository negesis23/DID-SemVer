from __future__ import annotations

from typing import List, Set

from pydantic import BaseModel, Field

from didsemver.adapters.analysis.ast_analyzer.code_finding import CodeFinding


class CodeAuditResult(BaseModel):
    exists: bool
    language: str = "unknown"
    symbols_found: Set[str] = Field(default_factory=set)
    findings: List[CodeFinding] = Field(default_factory=list)
    stripped_code: str = ""
    real_assertions: int = 0
    skipped_tests: int = 0
