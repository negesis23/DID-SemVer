from __future__ import annotations

from typing import TYPE_CHECKING

from didsemver.entrypoints.tui.framebuffer.ansi_palette import BG_DEEP, FG_TEXT, RGB

if TYPE_CHECKING:
    from didsemver.entrypoints.tui.framebuffer.canvas2_d import Canvas2D


class Canvas2DPutMixin:
    """Behaviour mixin: `Canvas2D.put`."""

    def put(  # type: ignore[misc]
        self: Canvas2D,
        wx: int,
        wy: int,
        ch: str,
        fg: RGB = FG_TEXT,
        bg: RGB = BG_DEEP,
        bold: bool = False,
    ) -> None:
        sx, sy = wx - self.cam_x, wy - self.cam_y
        if 0 <= sx < self.view_w and 0 <= sy < self.view_h:
            self.cells[sy][sx] = (ch, fg, bg, bold)
