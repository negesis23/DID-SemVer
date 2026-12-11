from __future__ import annotations

from didsemver.domain.models import Category, GovernanceSnapshot
from didsemver.entrypoints.tui.framebuffer import BG_DEEP, C_AMBER, C_EMERALD, FG_BRIGHT, Canvas2D, HitBox


def render_blast(c: Canvas2D, snap: GovernanceSnapshot, sel: str | None) -> None:
    c.text(4, 1, "ATOMIC BLAST-RADIUS & INVARIANT HEATMAP", C_AMBER, BG_DEEP, True)
    k2 = [r for r in snap.rules.values() if r.category == Category.K2_INVARIANT][:7]
    feats = snap.features or ["FEAT_CORE"]
    for fi, f in enumerate(feats[:5]):
        c.text(28 + fi * 18, 3, f[:15], C_EMERALD, BG_DEEP, True)
    for ri, r in enumerate(k2):
        wy = 5 + ri * 3
        c.text(4, wy, f"{r.rule_id:<14}", C_AMBER, BG_DEEP, True)
        for fi, f in enumerate(feats[:5]):
            wx = 28 + fi * 18
            hv = any(
                v.rule_id == r.rule_id and f"/{f}/" in v.source_file.replace("\\", "/")
                for v in snap.violations
            )
            lbl = " ✖ BLOCKER " if hv else " ✔ BOUND   "
            c.text(wx, wy, lbl, FG_BRIGHT if hv else C_EMERALD, (90, 20, 35) if hv else (16, 48, 38), True)
            c.hitboxes.append(HitBox(
                f"blast:{r.rule_id}:{f}",
                "node",
                wx - c.cam_x,
                wy - c.cam_y,
                len(lbl),
                1,
                f"{r.rule_id}->{f}",
                {"detail": f"{r.rule_id}->{f}", "constraint": r.spec.constraint},
            ))
