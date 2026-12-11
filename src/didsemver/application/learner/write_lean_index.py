from __future__ import annotations

from pathlib import Path

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.adapters.config import load_config
from didsemver.adapters.plugins.agent_catalog import resolve_cli_invocation
from didsemver.resources.template_renderer import render_template


def write_lean_index(project_root: Path) -> Path:
    cfg = load_config(project_root)
    snap = scan_governance(project_root)
    idx_path = project_root / ".agent-gov" / "LEAN_INDEX.md"
    idx_path.parent.mkdir(parents=True, exist_ok=True)
    _, _, _, cli_str = resolve_cli_invocation()
    max_msg = cfg.telemetry.doc_preview_chars

    content = render_template(
        "learner/LEAN_INDEX.md.j2",
        short_version=snap.version.short_format(),
        stage_code=snap.version.stage.value,
        profile=snap.profile,
        manifest_state=snap.manifest_state,
        gatekeeper_reason=snap.gatekeeper_reason,
        features_count=len(snap.features),
        features_str=", ".join(snap.features) or "NONE",
        cli_str=cli_str,
        violations=[{"code": v.code, "message": v.message[:max_msg]} for v in snap.violations[:5]],
    )
    idx_path.write_text(content, encoding="utf-8")
    return idx_path
