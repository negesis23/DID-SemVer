from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from didsemver.domain.models.category import Category
from didsemver.domain.models.rule_spec import RuleSpec


class RuleNode(BaseModel):
    model_config = ConfigDict(extra="ignore")
    rule_id: str
    category: Category
    module: str
    feature: str = ""
    title: str
    file_path: str
    line_no: int = 1
    enforcement_stage: str = "0x02-ALP"
    version_weight: str = "MINOR"
    semantic_label: str = "feat"
    spec: RuleSpec = Field(default_factory=RuleSpec)
    checkboxes_total: int = 0
    checkboxes_done: int = 0
    content_hash: str = ""

    @property
    def binds_code(self) -> bool:
        return bool(self.spec.impl.files or self.spec.impl.tests or self.spec.impl.symbols)
