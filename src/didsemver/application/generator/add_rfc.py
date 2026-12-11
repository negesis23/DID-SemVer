from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

import yaml

from didsemver.adapters.config import load_config
from didsemver.domain.models import Category
from didsemver.resources.template_renderer import render_template


def add_rfc(
    project_root: Path,
    title: str,
    summary: str = "",
    motivation: str = "",
    proposal: str = "",
    status: str = "draft",
) -> Dict[str, Any]:
    cfg = load_config(project_root)
    rfc_dir = project_root / ".agent-gov" / Category.K2_INVARIANT.dir_name / "RFC"
    rfc_dir.mkdir(parents=True, exist_ok=True)
    nums = [int(m.group(1)) for p in rfc_dir.glob("RFC-*.md") if (m := re.match(r"RFC-(\d+)", p.name))]
    rfc_id = f"RFC-{max(nums, default=0) + 1:03d}"
    slug = re.sub(r"[^a-z0-9]+", "-", title.strip().lower()).strip("-") or "proposal"
    out_path = rfc_dir / f"{rfc_id}-{slug[:cfg.telemetry.slug_max_chars]}.md"
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    block = {
        "target": title.strip(),
        "constraint": f"[{status.upper()}] {proposal.strip() or title.strip()}",
        "verification": "RFC reviewed and accepted before promoting dependent features to 0x02-ALP.",
        "citation_tag": f"K2:{rfc_id}",
    }
    content = render_template(
        "artifacts/RFC.md.j2",
        rfc_id=rfc_id,
        status=status,
        title=title.strip(),
        today=today,
        yaml_str=yaml.safe_dump(block, sort_keys=False).strip(),
        summary=summary.strip() or title.strip(),
        motivation=motivation.strip() or "Explain why this architectural change is needed.",
        proposal=proposal.strip() or "Outline design, migration, and backward compatibility.",
    )
    out_path.write_text(content, encoding="utf-8")
    return {"ok": True, "rfc_id": rfc_id, "status": status, "file": str(out_path)}
