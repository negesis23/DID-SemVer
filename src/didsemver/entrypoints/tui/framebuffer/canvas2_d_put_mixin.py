from __future__ import annotations

from didsemver.entrypoints.tui.framebuffer.ansi_palette import BG_DEEP, FG_TEXT, RGB


class Canvas2DPutMixin:
    """Behaviour mixin: `Canvas2D.put`."""

    def put(
        self,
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
