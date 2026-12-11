from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

from didsemver.adapters.config import load_config
from didsemver.resources.template_renderer import render_template


def _write_legacy_debt_report(project_root: Path, discovery: Dict[str, Any]) -> Path:
    cfg = load_config(project_root)
    out = project_root / ".agent-gov" / "LEGACY_DEBT.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    max_msg = cfg.telemetry.doc_preview_chars
    debt_rows = [
        {**item, "safe_message": str(item["message"]).replace("|", "\\|")[:max_msg]}
        for item in discovery["legacy_debt"][:cfg.analysis.max_debt_items]
    ]
    content = render_template(
        "adopter/LEGACY_DEBT.md.j2",
        now=now,
        detected_profile=discovery["detected_profile"],
        legacy_debt_count=discovery["legacy_debt_count"],
        legacy_debt=debt_rows,
    )
    out.write_text(content, encoding="utf-8")
    return out
