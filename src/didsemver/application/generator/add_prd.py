from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

from didsemver.application.generator.norm_feat import _norm_feat
from didsemver.application.generator.unique_prefix import _unique_prefix
from didsemver.domain.models import Category
from didsemver.resources.template_renderer import render_template


def add_prd(
    project_root: Path,
    title: str,
    problem: str = "",
    users: str = "",
    metrics: Optional[List[str]] = None,
    feature_name: str = "",
) -> Dict[str, Any]:
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if feature_name:
        feat, clean = _norm_feat(feature_name)
        prefix = _unique_prefix(project_root, feat, clean)
        out_path = project_root / ".agent-gov" / Category.K3_DOMAIN.dir_name / feat / "PRD.md"
        cat_tag = f"K3:PRD-{prefix}"
        rule_id = f"PRD-{prefix}"
    else:
        out_path = project_root / ".agent-gov" / Category.K2_INVARIANT.dir_name / "PRD.md"
        cat_tag = "K2:PRD-01"
        rule_id = "PRD-01"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    m_list = metrics or ["Adoption rate and zero P0 governance regressions"]
    block = {
        "target": title.strip(),
        "constraint": problem.strip() or f"Deliver {title.strip()} with measurable business impact.",
        "verification": "; ".join(m_list),
        "citation_tag": cat_tag,
    }
    content = render_template(
        "artifacts/PRD.md.j2",
        rule_id=rule_id,
        title=title.strip(),
        today=today,
        yaml_str=yaml.safe_dump(block, sort_keys=False).strip(),
        problem=problem.strip() or "Define user pain point and business objective.",
        users=users.strip() or "Primary application users and engineering stakeholders.",
        metrics=m_list,
    )
    out_path.write_text(content, encoding="utf-8")
    return {"ok": True, "prd_id": rule_id, "file": str(out_path)}
