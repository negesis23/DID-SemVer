from __future__ import annotations

from typing import Optional

from didsemver.domain.models import RuleNode, Severity, Stage, Violation


def _v(code: str, gate: Stage, msg: str, rule: Optional[RuleNode] = None, file: str = "", line: int = 1, severity: Severity = Severity.BLOCKER) -> Violation:
    return Violation(
        code=code,
        severity=severity,
        rule_id=rule.rule_id if rule else "",
        source_file=file or (rule.file_path if rule else ""),
        line_no=line or (rule.line_no if rule else 1),
        message=msg,
        gate=gate.value,
    )
