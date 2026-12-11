from __future__ import annotations

from pathlib import Path

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.adapters.config import load_config
from didsemver.domain.models import Category, GovernanceSnapshot
from didsemver.resources.template_renderer import render_template


def generate_llms_txt(project_root: Path, snap: GovernanceSnapshot | None = None) -> list[str]:
    cfg = load_config(project_root)
    s = snap or scan_governance(project_root)
    k2 = [r for r in s.rules.values() if r.category == Category.K2_INVARIANT]
    project_name = project_root.name or "Project"

    p_llms = project_root / "llms.txt"
    p_llms.write_text(
        render_template(
            "docs/llms.txt.j2",
            project_name=project_name,
            short_version=s.version.short_format(),
            gov_digest=s.version.gov_digest(),
            profile=s.profile,
            stage_value=s.version.stage.value,
            features_count=len(s.features),
            features=s.features,
            k2_count=len(k2),
            k2_items=[{
                "rule_id": r.rule_id,
                "module": r.module,
                "summary": (r.spec.constraint or r.title)[:cfg.telemetry.doc_preview_chars],
            } for r in k2],
        ),
        encoding="utf-8",
    )

    chunks = []
    gov_dir = project_root / ".agent-gov"
    for cat in (Category.K1_KERNEL, Category.K2_INVARIANT, Category.K3_DOMAIN):
        cdir = gov_dir / cat.dir_name
        if cdir.is_dir():
            for md_p in sorted(cdir.rglob("*.md")):
                chunks.append({
                    "rel_path": md_p.relative_to(project_root).as_posix(),
                    "content": md_p.read_text(encoding="utf-8").strip(),
                })
    p_full = project_root / "llms-full.txt"
    p_full.write_text(
        render_template(
            "docs/llms_full.txt.j2", project_name=project_name, short_version=s.version.short_format(),
            chunks=chunks,
        ),
        encoding="utf-8",
    )
    return [str(p_llms), str(p_full)]
