from __future__ import annotations

from collections import deque
from pathlib import Path
from typing import TYPE_CHECKING, Any

from didsemver.adapters.analysis.scanner import scan_governance

if TYPE_CHECKING:
    from didsemver.domain.models import RuleNode


def compute_blast_radius(project_root: Path, rule_id: str) -> dict[str, Any]:
    tid = rule_id.strip().upper()
    snap = scan_governance(project_root)

    # Build reverse adjacency graph: dep -> list[dependent_rule_id]
    rev: dict[str, list[str]] = {}
    for rid, node in snap.rules.items():
        for dep in node.spec.depends:
            rev.setdefault(dep, []).append(rid)

    visited: set[str] = set()
    direct = sorted(set(rev.get(tid, [])))
    queue = deque(direct)
    impacted: list[dict[str, Any]] = []
    while queue:
        cur = queue.popleft()
        if cur in visited or cur == tid:
            continue
        visited.add(cur)
        cur_node: RuleNode | None = snap.rules.get(cur)
        risks = [r.model_dump() for r in cur_node.spec.normalized_risks()] if cur_node else []
        impacted.append({
            "rule_id": cur,
            "module": cur_node.module if cur_node else "",
            "feature": cur_node.feature if cur_node else "",
            "direct": cur in direct,
            "potential_risks": risks,
        })
        for nxt in sorted(rev.get(cur, [])):
            if nxt not in visited:
                queue.append(nxt)

    src_node = snap.rules.get(tid)
    src_risks = [r.model_dump() for r in src_node.spec.normalized_risks()] if src_node else []
    high_risk_count = sum(
        1
        for item in impacted
        if any(r.get("level") in ("HIGH", "CRITICAL") for r in item.get("potential_risks", []))
    )
    return {
        "source_rule": tid,
        "exists": tid in snap.rules,
        "potential_risks": src_risks,
        "high_risk_impacted_count": high_risk_count,
        "direct_count": len(direct),
        "impacted_count": len(impacted),
        "impacted": impacted,
    }
