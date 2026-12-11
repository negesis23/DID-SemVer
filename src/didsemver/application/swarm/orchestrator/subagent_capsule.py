from __future__ import annotations

from pydantic import BaseModel


class SubagentCapsule(BaseModel):
    subagent_id: str
    feature: str
    role: str
    semver: str
    short_version: str
    cited_rules: list[str]
    scoped_files: list[str]
    capsule_hash: str
    prompt_payload: str
