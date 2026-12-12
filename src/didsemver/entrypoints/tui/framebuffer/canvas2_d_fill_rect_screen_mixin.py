from __future__ import annotations

from typing import TYPE_CHECKING

from didsemver.entrypoints.tui.framebuffer.ansi_palette import FG_TEXT, RGB

if TYPE_CHECKING:
    from didsemver.entrypoints.tui.framebuffer.canvas2_d import Canvas2D


class Canvas2DFillRectScreenMixin:
    """Behaviour mixin: `Canvas2D.fill_rect_screen`."""

    def fill_rect_screen(self: Canvas2D, sx: int, sy: int, w: int, h: int, bg: RGB) -> None:  # type: ignore[misc]
        for dy in range(h):
            for dx in range(w):
                self.put_screen(sx + dx, sy + dy, " ", FG_TEXT, bg, False)
