from __future__ import annotations

from pathlib import Path

from didsemver.adapters.analysis.scanner import scan_governance
from didsemver.domain.models import GovernanceSnapshot
from didsemver.entrypoints.tui.canvas_tui.did_sem_ver_canvas_tui_handle_click_mixin import (
    DidSemVerCanvasTUIHandleClickMixin,
)
from didsemver.entrypoints.tui.canvas_tui.did_sem_ver_canvas_tui_render_frame_mixin import (
    DidSemVerCanvasTUIRenderFrameMixin,
)
from didsemver.entrypoints.tui.canvas_tui.did_sem_ver_canvas_tui_run_mixin import DidSemVerCanvasTUIRunMixin
from didsemver.entrypoints.tui.framebuffer import C_AMBER, C_CYAN, C_EMERALD, C_TEAL, C_VIOLET


class DidSemVerCanvasTUI(
    DidSemVerCanvasTUIRenderFrameMixin,
    DidSemVerCanvasTUIHandleClickMixin,
    DidSemVerCanvasTUIRunMixin,
):
    TABS = [
        ("dag", "1: DAG TOPOLOGY", C_CYAN),
        ("loop", "2: STAGE GATES", C_EMERALD),
        ("semver", "3: SEMVER ANATOMY", C_VIOLET),
        ("blast", "4: BLAST RADIUS", C_AMBER),
        ("agents", "5: HOOKS & SUBAGENTS", C_TEAL),
    ]

    def __init__(self, project_root: Path) -> None:
        self.project_root = project_root
        self.snap: GovernanceSnapshot = scan_governance(project_root)
        self.tab: str = "dag"
        self.cam_x: int = -2
        self.cam_y: int = -4
        self.selected_id: str | None = None
        self.status_msg = "Drag to pan · Tap/Click nodes · [C] Compile · [Q] Quit"
        self._dragging: bool = False
        self._drag_moved: bool = False
        self._drag_last_x: int = 0
        self._drag_last_y: int = 0
