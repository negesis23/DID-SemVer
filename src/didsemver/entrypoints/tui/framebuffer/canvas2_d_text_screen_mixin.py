from __future__ import annotations

from typing import TYPE_CHECKING

from didsemver.entrypoints.tui.framebuffer.ansi_palette import BG_HEADER, FG_TEXT, RGB

if TYPE_CHECKING:
    from didsemver.entrypoints.tui.framebuffer.canvas2_d import Canvas2D


class Canvas2DTextScreenMixin:
    """Behaviour mixin: `Canvas2D.text_screen`."""

    def text_screen(  # type: ignore[misc]
        self: Canvas2D,
        sx: int,
        sy: int,
        s: str,
        fg: RGB = FG_TEXT,
        bg: RGB = BG_HEADER,
        bold: bool = False,
    ) -> None:
        for i, ch in enumerate(s):
            self.put_screen(sx + i, sy, ch, fg, bg, bold)
