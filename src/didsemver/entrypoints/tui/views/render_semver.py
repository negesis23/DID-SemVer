from __future__ import annotations

from didsemver.domain.models import GovernanceSnapshot, Stage
from didsemver.entrypoints.tui.framebuffer import (
    BG_DEEP,
    BG_PANEL,
    C_AMBER,
    C_CYAN,
    C_EMERALD,
    C_TEAL,
    C_VIOLET,
    FG_BRIGHT,
    FG_MUTED,
    Canvas2D,
)
from didsemver.entrypoints.tui.views.node import _node


def render_semver(c: Canvas2D, snap: GovernanceSnapshot, sel: str | None) -> None:
    v = snap.version
    short_v, full = v.short_format(), v.format()
    c.text(
        4, 1, "DUAL-LAYER DID-SEMVER ANATOMY (HUMAN SEMVER 2.0.0 + 6-POINT VECTOR)", C_VIOLET, BG_DEEP, True,
    )
    c.box(4, 3, max(92, len(full) + 6), 6, C_VIOLET, BG_PANEL, title="DUAL-LAYER ACTIVE VERSION", double=True)
    c.text(7, 5, f"Layer-1 Short : v{short_v}  (digest: {v.gov_digest()})", C_EMERALD, BG_PANEL, True)
    c.text(7, 6, f"Layer-2 Vector: {full}", FG_BRIGHT, BG_PANEL, True)
    deps = sum(len(r.spec.depends) for r in snap.rules.values())
    segs = [
        ("STAGE", v.stage.code, v.stage.label, C_TEAL),
        ("LABEL", f"+{v.semantic_label}{'!' if v.breaking else ''}", "Conventional", C_EMERALD),
        (
            "COUNTERS",
            f"{v.k1_kernel}.{v.k2_invariant}.{v.k3_major}.{v.k3_minor}.{v.k3_patch}",
            f"Epoch {v.epoch}",
            C_CYAN,
        ),
        (
            "RELATIONS",
            f"6-Pt ({deps} edges)",
            f"TSK:{len(v.tsk_citations)} ISS:{len(v.iss_citations)}",
            C_AMBER,
        ),
        ("AST_PROOF", f"~{v.ast_proof}", f"Manifest {snap.manifest_state}", C_VIOLET),
    ]
    for i, (k, val, desc, col) in enumerate(segs):
        _node(
            c, sel, f"seg:{k}", 4 + i * 22, 11, 20, 6, k, val[:16], desc[:16], col,
            {"detail": f"{k}: {val}", "constraint": desc, "footer": desc}, col,
        )
    for idx, st in enumerate(Stage):
        col = C_EMERALD if st == v.stage else (C_CYAN if st.order < v.stage.order else FG_MUTED)
        _node(
            c, sel, f"stg:{st.code}", 4 + idx * 18, 20, 16, 5, st.code, st.label[:12],
            "ACTIVE" if st == v.stage else "GATE", col,
            {"detail": st.code, "constraint": st.label, "footer": "Stage"}, col,
        )
