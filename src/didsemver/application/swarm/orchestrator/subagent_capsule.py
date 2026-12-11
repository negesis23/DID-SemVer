from __future__ import annotations

from typing import List

from pydantic import BaseModel


class SubagentCapsule(BaseModel):
    subagent_id: str; feature: str; role: str; semver: str; short_version: str
    cited_rules: List[str]; scoped_files: List[str]; capsule_hash: str; prompt_payload: str
