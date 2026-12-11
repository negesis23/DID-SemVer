from __future__ import annotations

from pathlib import Path
from typing import Any

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.domain.models import Category, Stage
from didsemver.resources.template_renderer import render_template


def generate_pr_and_release_templates(project_root: Path) -> list[str]:
    snap = scan_governance(project_root)
    k3 = [r for r in snap.rules.values() if r.category == Category.K3_DOMAIN]
    affected_features: list[dict[str, Any]] = []
    for feat in snap.features:
        f_rules = [r for r in k3 if r.feature == feat]
        stage = max(
            (Stage.from_code(r.enforcement_stage) for r in f_rules), key=lambda s: s.order,
        ).code if f_rules else snap.version.stage.code
        affected_features.append({"feature": feat, "stage": stage, "rules_count": len(f_rules)})

    created: list[str] = []
    pr_tpl = render_template(
        "git/PULL_REQUEST_TEMPLATE.md.j2",
        short_version=snap.version.short_format(),
        full_vector=snap.version.format(),
        merkle_root=snap.merkle_root,
        gatekeeper_passed=snap.gatekeeper_passed,
        gatekeeper_reason=snap.gatekeeper_reason,
        affected_features=affected_features,
        evidence=[e.model_dump() for e in snap.evidence],
    )
    for rel in (".github/PULL_REQUEST_TEMPLATE.md", ".gitlab/merge_request_templates/DIDSemVer.md"):
        p = project_root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(pr_tpl, encoding="utf-8")
        created.append(str(p))
    return created
