from __future__ import annotations

from pydantic import BaseModel


class SubagentReceipt(BaseModel):
    subagent_id: str
    feature: str
    role: str
    status: str
    semver: str
    short_version: str
    capsule_hash: str
    started_at: str
    finished_at: str
    output_summary: str
    key_id: str = ""
    signature: str = ""
