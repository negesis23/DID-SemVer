from __future__ import annotations

from typing import TYPE_CHECKING

from didsemver.entrypoints.tui.framebuffer.ansi_palette import BG_HEADER, FG_TEXT, RGB

if TYPE_CHECKING:
    from didsemver.entrypoints.tui.framebuffer.canvas2_d import Canvas2D


class Canvas2DPutScreenMixin:
    """Behaviour mixin: `Canvas2D.put_screen`."""

    def put_screen(  # type: ignore[misc]
        self: Canvas2D,
        sx: int,
        sy: int,
        ch: str,
        fg: RGB = FG_TEXT,
        bg: RGB = BG_HEADER,
        bold: bool = False,
    ) -> None:
        if 0 <= sx < self.view_w and 0 <= sy < self.view_h:
            self.cells[sy][sx] = (ch, fg, bg, bold)
