from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

from didsemver.adapters.config import load_config
from didsemver.domain.models import Category
from didsemver.resources.template_renderer import render_template


def add_adr(
    project_root: Path,
    title: str,
    context: str = "",
    decision: str = "",
    consequences: str = "",
    depends: Optional[List[str]] = None,
) -> Dict[str, Any]:
    cfg = load_config(project_root)
    adr_dir = project_root / ".agent-gov" / Category.K2_INVARIANT.dir_name / "ADR"
    adr_dir.mkdir(parents=True, exist_ok=True)
    existing_nums = [int(m.group(1)) for p in adr_dir.glob("ADR-*.md") if (m := re.match(r"ADR-(\d+)", p.name))]
    adr_id = f"ADR-{max(existing_nums, default=0) + 1:03d}"
    slug = re.sub(r"[^a-z0-9]+", "-", title.strip().lower()).strip("-") or "decision"
    out_path = adr_dir / f"{adr_id}-{slug[:cfg.telemetry.slug_max_chars]}.md"
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    block = {
        "target": title.strip(),
        "depends": depends or [],
        "constraint": decision.strip() or f"Follow {adr_id}: {title.strip()}",
        "verification": consequences.strip() or "Verified via architecture review and automated tests.",
        "citation_tag": f"K2:{adr_id}",
    }
    content = render_template(
        "artifacts/ADR.md.j2",
        adr_id=adr_id,
        title=title.strip(),
        today=today,
        yaml_str=yaml.safe_dump(block, sort_keys=False).strip(),
        context=context.strip() or "Architectural decision recorded for governance traceability.",
        decision=decision.strip() or title.strip(),
        consequences=consequences.strip() or "All dependent features referencing this ADR must comply.",
    )
    out_path.write_text(content, encoding="utf-8")
    return {"ok": True, "adr_id": adr_id, "file": str(out_path)}
