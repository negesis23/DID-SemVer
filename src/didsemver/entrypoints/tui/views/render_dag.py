from __future__ import annotations

from pathlib import Path

from didsemver.domain.models import Category, GovernanceSnapshot, RuleNode
from didsemver.entrypoints.tui.framebuffer import BG_DEEP, C_AMBER, C_CYAN, C_EMERALD, C_ROSE, Canvas2D
from didsemver.entrypoints.tui.views.node import _node


def render_dag(c: Canvas2D, snap: GovernanceSnapshot, sel: str | None) -> None:
    c.text(4, 1, "TIER 1 · 01_META_KERNEL", C_CYAN, BG_DEEP, True)
    c.text(42, 1, "TIER 2 · 02_ARCH_INVARIANTS", C_AMBER, BG_DEEP, True)
    c.text(82, 1, f"TIER 3 · 03_DOMAIN_TOPOLOGY ({snap.profile})", C_EMERALD, BG_DEEP, True)

    k1 = [r for r in snap.rules.values() if r.category == Category.K1_KERNEL][:6]
    k2 = [r for r in snap.rules.values() if r.category == Category.K2_INVARIANT][:6]
    fmap: dict[str, list[RuleNode]] = {}
    for r in snap.rules.values():
        if r.category == Category.K3_DOMAIN:
            fmap.setdefault(r.feature or Path(r.file_path).parent.name, []).append(r)

    for i, r in enumerate(k1):
        _node(
            c,
            sel,
            f"k1:{r.rule_id}",
            4,
            3 + i * 6,
            30,
            5,
            r.module[:22],
            r.title[:26],
            r.rule_id,
            C_CYAN,
            {
                "detail": r.rule_id,
                "constraint": r.spec.constraint or r.spec.target,
                "footer": r.enforcement_stage,
            },
            C_CYAN,
        )
    for i, r in enumerate(k2):
        err = any(v.rule_id == r.rule_id for v in snap.violations)
        _node(
            c,
            sel,
            f"k2:{r.rule_id}",
            42,
            3 + i * 6,
            32,
            5,
            r.module[:24],
            r.title[:28],
            f"{r.rule_id} {'[VETO]' if err else '[OK]'}",
            C_ROSE if err else C_AMBER,
            {
                "detail": r.rule_id,
                "constraint": r.spec.constraint or r.spec.target,
                "footer": r.spec.citation_tag,
            },
            C_ROSE if err else C_EMERALD,
        )
    for i, (ft, rl) in enumerate(sorted(fmap.items())):
        err = any(f'/{ft}/' in v.source_file.replace('\\', '/') for v in snap.violations)
        _node(
            c,
            sel,
            f"k3:{ft}",
            82,
            3 + i * 7,
            34,
            6,
            ft,
            f"{len(rl)} bound rules",
            f"STAGE: {rl[0].enforcement_stage if rl else '0x00-DRF'}",
            C_ROSE if err else C_EMERALD,
            {
                "detail": ft,
                "constraint": ", ".join(x.rule_id for x in rl[:5]),
                "footer": "VIOLATION" if err else "CLEAN",
            },
            C_ROSE if err else C_EMERALD,
        )

    for i in range(min(4, len(k1), len(k2))):
        c.wire_h_elbow(34, 5 + i * 6, 41, 5 + i * 6, C_CYAN)
    for i in range(min(4, len(k2))):
        if fmap:
            c.wire_h_elbow(74, 5 + i * 6, 81, 6 + (i % len(fmap)) * 7, C_AMBER)
