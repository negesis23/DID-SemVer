from __future__ import annotations

from didsemver.domain.models import GovernanceSnapshot
from didsemver.entrypoints.tui.framebuffer import (
    BG_DEEP,
    C_AMBER,
    C_BLUE,
    C_CYAN,
    C_EMERALD,
    C_ROSE,
    C_TEAL,
    C_VIOLET,
    Canvas2D,
)
from didsemver.entrypoints.tui.views.node import _node


def render_loop(c: Canvas2D, snap: GovernanceSnapshot, sel: str | None) -> None:
    c.text(4, 1, "EVIDENCE-BASED STAGE-GATE COMPILATION PIPELINE", C_EMERALD, BG_DEEP, True)
    steps = [
        ("1. SPEC", "markdown-it+YAML", C_CYAN), ("2. AST", "Python+Pygments", C_CYAN),
        ("3. STUBS", "Anti-Cheat Gate", C_BLUE), ("4. VETO", "K2 Invariants", C_AMBER),
        ("5. EXEC", "Verify Cmd", C_EMERALD), ("6. MERKLE", "AST Merkle Root", C_VIOLET),
        ("7. SIGN", "Ed25519+Ledger", C_TEAL),
    ]
    for i, (t, sub, col) in enumerate(steps):
        wx, wy = 4 + (i % 4) * 29, 4 + (i // 4) * 9
        _node(
            c, sel, f"step:{i+1}", wx, wy, 25, 6, t, sub, f"STAGE {i+1}/7", col,
            {"detail": t, "constraint": sub, "footer": sub}, col,
        )
        if i % 4 < 3 and i < len(steps) - 1:
            c.wire_h_elbow(wx + 25, wy + 3, wx + 28, wy + 3, col)
    gcol = C_EMERALD if snap.gatekeeper_passed else C_ROSE
    _node(
        c,
        sel,
        "gate:status",
        4,
        22,
        54,
        6,
        "GATEKEEPER",
        snap.gatekeeper_reason,
        "PASS" if snap.gatekeeper_passed else "FAIL",
        gcol,
        {
            "detail": snap.gatekeeper_reason,
            "constraint": "Fail-closed evidence gate",
            "footer": "[C] Compile",
        },
        gcol,
    )
