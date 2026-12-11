from __future__ import annotations

from pathlib import Path

from didsemver.adapters.telemetry.ledger import list_memories, tail_telemetry
from didsemver.application.swarm.orchestrator import list_receipts
from didsemver.domain.models import GovernanceSnapshot
from didsemver.entrypoints.tui.framebuffer import (
    BG_DEEP,
    C_CYAN,
    C_EMERALD,
    C_ROSE,
    C_TEAL,
    C_VIOLET,
    Canvas2D,
)
from didsemver.entrypoints.tui.views.node import _node


def render_agents(c: Canvas2D, snap: GovernanceSnapshot, sel: str | None) -> None:
    c.text(4, 1, "OFFICIAL HOOKS · SIGNED SUBAGENTS & MEMORY VAULT", C_TEAL, BG_DEEP, True)
    root = Path(snap.root_dir)
    receipts, tels, mems = list_receipts(root), tail_telemetry(root, 5), list_memories(root, 5)
    for i, r in enumerate(receipts[:5]):
        st = r.get("status", "UNKNOWN")
        col = C_EMERALD if st == "COMPLETED" else C_ROSE
        _node(
            c,
            sel,
            f"sub:{r.get('subagent_id')}",
            4,
            4 + i * 6,
            44,
            5,
            r.get("subagent_id", "SUB"),
            f"{r.get('feature')} · {r.get('role')}",
            st,
            col,
            {
                "detail": r.get("subagent_id", ""),
                "constraint": r.get("output_summary", ""),
                "footer": r.get("capsule_hash", ""),
            },
            col,
        )
    for i, ev in enumerate(reversed(tels)):
        _node(
            c, sel, f"tel:{ev.get('event_id')}", 54, 4 + i * 5, 38, 4, ev.get("event_type", "EVT")[:20],
            ev.get("agent_cli", "cli"), ev.get("timestamp", "")[11:19], C_CYAN,
            {"detail": ev.get("event_id", ""), "constraint": str(ev.get("details", {}))[:90]}, C_CYAN,
        )
    for i, mem in enumerate(reversed(mems)):
        _node(
            c, sel, f"mem:{mem.get('snapshot_id')}", 96, 4 + i * 5, 36, 4, mem.get("snapshot_id", "MEM"),
            mem.get("summary", "")[:28], mem.get("scope", ""), C_VIOLET,
            {"detail": mem.get("snapshot_id", ""), "constraint": mem.get("summary", "")}, C_VIOLET,
        )
