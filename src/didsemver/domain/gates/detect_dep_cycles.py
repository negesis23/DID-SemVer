from __future__ import annotations

from typing import Dict, List, Set, Tuple

from didsemver.domain.gates.v import _v
from didsemver.domain.models import RuleNode, Stage, Violation


def _detect_dep_cycles(rules: Dict[str, RuleNode], inactive: Set[str]) -> List[Violation]:
    out: List[Violation] = []
    state: Dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=done
    reported: Set[Tuple[str, str]] = set()

    def dfs(rid: str, stack: List[str]) -> None:
        state[rid] = 1
        node = rules.get(rid)
        if node and node.feature not in inactive:
            for dep in node.spec.depends:
                if dep not in rules:
                    continue
                if state.get(dep, 0) == 1:
                    edge = (rid, dep)
                    if edge not in reported:
                        reported.add(edge)
                        out.append(_v("DEP_CYCLE", Stage.DRF, f"Dependency cycle detected: `{rid}` -> `{dep}`", node))
                elif state.get(dep, 0) == 0:
                    dfs(dep, [*stack, dep])
        state[rid] = 2

    for rid, node in rules.items():
        if node.feature not in inactive and state.get(rid, 0) == 0:
            dfs(rid, [rid])
    return out
