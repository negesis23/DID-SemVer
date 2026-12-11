from __future__ import annotations

from didsemver.domain.gates.v import _v
from didsemver.domain.models import RuleNode, Stage, Violation


def _detect_dep_cycles(rules: dict[str, RuleNode], inactive: set[str]) -> list[Violation]:
    out: list[Violation] = []
    state: dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=done
    reported: set[tuple[str, str]] = set()

    def dfs(rid: str, stack: list[str]) -> None:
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
                        out.append(_v(
                            "DEP_CYCLE",
                            Stage.DRF,
                            f"Dependency cycle detected: `{rid}` -> `{dep}`",
                            node,
                        ))
                elif state.get(dep, 0) == 0:
                    dfs(dep, [*stack, dep])
        state[rid] = 2

    for rid, node in rules.items():
        if node.feature not in inactive and state.get(rid, 0) == 0:
            dfs(rid, [rid])
    return out
