from __future__ import annotations

from didsemver.entrypoints.tui.framebuffer.ansi_palette import BG_HEADER, FG_TEXT, RGB


class Canvas2DPutScreenMixin:
    """Behaviour mixin: `Canvas2D.put_screen`."""

    def put_screen(
        self,
        sx: int,
        sy: int,
        ch: str,
        fg: RGB = FG_TEXT,
        bg: RGB = BG_HEADER,
        bold: bool = False,
    ) -> None:
        if 0 <= sx < self.view_w and 0 <= sy < self.view_h:
            self.cells[sy][sx] = (ch, fg, bg, bold)
