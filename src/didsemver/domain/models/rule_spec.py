from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from didsemver.domain.models.forbid_clause import ForbidClause
from didsemver.domain.models.impl_binding import ImplBinding
from didsemver.domain.models.potential_risk import PotentialRisk
from didsemver.domain.models.require_clause import RequireClause
from didsemver.domain.models.verify_spec import VerifySpec


class RuleSpec(BaseModel):
    model_config = ConfigDict(extra="ignore")
    target: str = ""
    branch: str = ""
    issue: str = ""
    depends: list[str] = Field(default_factory=list)
    impl: ImplBinding = Field(default_factory=ImplBinding)
    verify: VerifySpec = Field(default_factory=VerifySpec)
    forbid: list[ForbidClause] = Field(default_factory=list)
    require: list[RequireClause] = Field(default_factory=list)
    ears: list[str] = Field(default_factory=list)
    potential_risk: Any = None
    constraint: str = ""
    verification: str = ""
    citation_tag: str = ""

    def normalized_risks(self) -> list[PotentialRisk]:
        raw = self.potential_risk
        if not raw:
            return []
        items = raw if isinstance(raw, list) else [raw]
        out: list[PotentialRisk] = []
        for item in items:
            if isinstance(item, PotentialRisk):
                out.append(item)
            elif isinstance(item, dict):
                out.append(PotentialRisk(
                    level=str(item.get("level", "MEDIUM")).upper(),
                    summary=str(item.get("summary", item.get("description", ""))),
                    mitigation=str(item.get("mitigation", "")),
                ))
            elif isinstance(item, str):
                s = item.strip()
                lvl = "MEDIUM"
                summary = s
                for cand in ("CRITICAL", "HIGH", "MEDIUM", "LOW"):
                    if s.upper().startswith(cand + ":") or s.upper().startswith(cand + " "):
                        lvl = cand
                        summary = s[len(cand):].lstrip(": ").strip()
                        break
                out.append(PotentialRisk(level=lvl, summary=summary))
        return out
