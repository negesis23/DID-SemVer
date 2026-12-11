from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

from didsemver.adapters.config import load_config
from didsemver.domain.models import Category
from didsemver.resources.template_renderer import render_template


def add_sop(
    project_root: Path,
    title: str,
    trigger: str = "",
    steps: Optional[List[str]] = None,
    rollback: str = "",
) -> Dict[str, Any]:
    cfg = load_config(project_root)
    sop_dir = project_root / ".agent-gov" / Category.K2_INVARIANT.dir_name / "SOP"
    sop_dir.mkdir(parents=True, exist_ok=True)
    nums = [int(m.group(1)) for p in sop_dir.glob("SOP-*.md") if (m := re.match(r"SOP-(\d+)", p.name))]
    sop_id = f"SOP-{max(nums, default=0) + 1:03d}"
    slug = re.sub(r"[^a-z0-9]+", "-", title.strip().lower()).strip("-") or "runbook"
    out_path = sop_dir / f"{sop_id}-{slug[:cfg.telemetry.slug_max_chars]}.md"
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    step_list = steps or ["Run `didsemver validate --strict`", "Execute deployment / recovery step", "Verify health & telemetry"]
    block = {
        "target": title.strip(),
        "constraint": f"Trigger: {trigger.strip() or 'Scheduled release or incident alert'}",
        "verification": rollback.strip() or "Rollback verified via `git revert` and `didsemver verify`.",
        "citation_tag": f"K2:{sop_id}",
    }
    content = render_template(
        "artifacts/SOP.md.j2",
        sop_id=sop_id,
        title=title.strip(),
        today=today,
        yaml_str=yaml.safe_dump(block, sort_keys=False).strip(),
        trigger=trigger.strip() or "On release or production incident.",
        steps=step_list,
        rollback=rollback.strip() or "Revert commit/tag and run `didsemver verify --json`.",
    )
    out_path.write_text(content, encoding="utf-8")
    return {"ok": True, "sop_id": sop_id, "file": str(out_path)}
