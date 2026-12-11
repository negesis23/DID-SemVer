from __future__ import annotations

from didsemver.entrypoints.tui.framebuffer.ansi_palette import FG_TEXT, RGB


class Canvas2DFillRectScreenMixin:
    """Behaviour mixin: `Canvas2D.fill_rect_screen`."""

    def fill_rect_screen(self, sx: int, sy: int, w: int, h: int, bg: RGB) -> None:
        for dy in range(h):
            for dx in range(w):
                self.put_screen(sx + dx, sy + dy, " ", FG_TEXT, bg, False)
