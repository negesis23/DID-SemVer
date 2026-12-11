from __future__ import annotations

from pathlib import Path

from didsemver.domain.compiler.violation_remediation import get_remediation
from didsemver.domain.models import GovernanceSnapshot
from didsemver.resources.template_renderer import render_template


def _write_violations_report(gov_dir: Path, snap: GovernanceSnapshot) -> None:
    enriched = [
        {
            "gate": v.gate,
            "code": v.code,
            "rule_id": v.rule_id,
            "source_file": v.source_file,
            "line_no": v.line_no,
            "message": v.message,
            "remediation": get_remediation(v.code, v.rule_id),
        }
        for v in snap.violations
    ]
    content = render_template(
        "compiler/VIOLATIONS.md.j2",
        gatekeeper_reason=snap.gatekeeper_reason,
        violations=enriched,
    )
    (gov_dir / "VIOLATIONS.md").write_text(content, encoding="utf-8")
