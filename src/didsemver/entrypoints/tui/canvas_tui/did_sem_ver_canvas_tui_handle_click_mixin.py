from __future__ import annotations

from typing import TYPE_CHECKING

from didsemver.domain.compiler import compile_and_bump
from didsemver.entrypoints.tui.framebuffer import HitBox

if TYPE_CHECKING:
    from didsemver.entrypoints.tui.canvas_tui.did_sem_ver_canvas_tui import DidSemVerCanvasTUI


class DidSemVerCanvasTUIHandleClickMixin:
    """Behaviour mixin: `DidSemVerCanvasTUI._handle_click`."""

    def _handle_click(self: DidSemVerCanvasTUI, sx: int, sy: int, hitboxes: list[HitBox]) -> bool:  # type: ignore[misc]
        for hb in reversed(hitboxes):
            if hb.x <= sx < hb.x + hb.w and hb.y <= sy < hb.y + hb.h:
                if hb.kind == "tab":
                    self.tab, self.cam_x, self.cam_y = hb.id, -2, -4
                    return True
                if hb.kind == "action":
                    if hb.id == "quit":
                        return False
                    if hb.id == "reset":
                        self.cam_x, self.cam_y = -2, -4
                    elif hb.id == "compile":
                        self.snap = compile_and_bump(self.project_root)
                        self.status_msg = f"Compiled -> v{self.snap.version.short_format()}"
                    return True
                if hb.kind == "node":
                    self.selected_id: str | None = hb.id
                    return True
        self.selected_id = None
        return True
