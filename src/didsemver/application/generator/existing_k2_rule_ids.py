from __future__ import annotations

from pathlib import Path

from didsemver.domain.models import Category
from didsemver.domain.parser import parse_governance_markdown


def _existing_k2_rule_ids(project_root: Path) -> list[str]:
    k2_dir = project_root / ".agent-gov" / Category.K2_INVARIANT.dir_name
    found: list[str] = []
    if k2_dir.is_dir():
        for md_p in sorted(k2_dir.glob("*.md")):
            rules, _ = parse_governance_markdown(md_p, Category.K2_INVARIANT)
            found.extend(rules.keys())
    return found
