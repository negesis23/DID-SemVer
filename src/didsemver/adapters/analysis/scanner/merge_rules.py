from __future__ import annotations

from didsemver.domain.models import RuleNode, Severity, Stage, Violation


def _merge_rules(
    rules: dict[str, RuleNode],
    incoming: dict[str, RuleNode],
    spec_viols: list[Violation],
) -> None:
    for rid, node in incoming.items():
        if rid in rules:
            prev = rules[rid]
            spec_viols.append(
                Violation(
                    code="RULE_ID_COLLISION",
                    severity=Severity.BLOCKER,
                    rule_id=rid,
                    source_file=node.file_path,
                    line_no=node.line_no,
                    message=f"Duplicate Rule ID `{rid}` collides with `{prev.file_path}:{prev.line_no}`",
                    gate=Stage.DRF.value,
                )
            )
        else:
            rules[rid] = node
