from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import yaml

from didsemver.domain.models import Category
from didsemver.resources.template_renderer import render_template


def learn_invariant(
    project_root: Path,
    rule_id: str,
    title: str,
    pattern: str,
    message: str,
    kind: str = "pattern",
    target: str = "source files",
) -> Path:
    inv_path = project_root / ".agent-gov" / Category.K2_INVARIANT.dir_name / "LEARNED_INVARIANTS.md"
    inv_path.parent.mkdir(parents=True, exist_ok=True)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    if not inv_path.exists():
        inv_path.write_text(render_template("learner/LEARNED_INVARIANTS_HEADER.md.j2"), encoding="utf-8")

    block = {
        "target": target,
        "constraint": f"[{today}] {message}",
        "forbid": [{"kind": kind, "scope": "source", "pattern": pattern, "message": message}],
    }
    section = render_template(
        "learner/LEARNED_RULE.md.j2",
        rule_id=rule_id.strip().upper(),
        title=title.strip(),
        today=today,
        yaml_str=yaml.safe_dump(block, sort_keys=False).strip(),
    )
    inv_path.write_text(inv_path.read_text(encoding="utf-8") + section, encoding="utf-8")
    return inv_path
