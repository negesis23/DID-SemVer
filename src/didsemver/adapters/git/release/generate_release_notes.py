from __future__ import annotations

from pathlib import Path
from typing import List

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.adapters.git.release.last_tag import _last_tag
from didsemver.domain.compiler.commits_since_last_tag import _commits_since_last_tag
from didsemver.domain.conventional import parse_conventional_commit
from didsemver.domain.models import Category
from didsemver.domain.narrator import narrate_version
from didsemver.resources.template_renderer import render_template


def generate_release_notes(project_root: Path, write_file: bool = True) -> str:
    snap = scan_governance(project_root)
    prev_tag = _last_tag(project_root)
    short_v = snap.version.short_format()
    human_narrative = narrate_version(snap.version, snap=snap, project_root=project_root, mode="narrative")

    highlights: List[str] = []
    for raw_msg in _commits_since_last_tag(project_root):
        cc = parse_conventional_commit(raw_msg, project_root=project_root)
        if cc.valid and (cc.breaking or cc.type in ("feat", "fix", "sec")):
            scope = f"**{cc.scope}**: " if cc.scope else ""
            highlights.append(f"`{cc.type}` {scope}{cc.description}")

    for r in snap.rules.values():
        if r.category != Category.K3_DOMAIN:
            continue
        feat_lbl = f"`{r.feature}`" if r.feature else f"`{r.rule_id}`"
        if r.spec.ears:
            highlights.append(f"{feat_lbl} — {r.spec.ears[0]}")
        elif not highlights:
            highlights.append(f"{feat_lbl} (`{r.rule_id}`): {r.title}")

    evidence = [e.model_dump() for e in snap.evidence]
    notes = render_template(
        "git/RELEASE_NOTES.md.j2",
        short_version=short_v,
        gov_digest=snap.version.gov_digest(),
        full_vector=snap.version.format(),
        human_narrative=human_narrative,
        highlights=highlights,
        evidence=evidence,
        profile=snap.profile,
        stage_code=snap.version.stage.code,
        merkle_root=snap.merkle_root,
        prev_tag=prev_tag,
    )
    if write_file:
        (project_root / "RELEASE_NOTES.md").write_text(notes, encoding="utf-8")
    return notes
