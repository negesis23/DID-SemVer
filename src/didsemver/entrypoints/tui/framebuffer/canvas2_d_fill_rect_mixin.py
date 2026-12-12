from __future__ import annotations

from typing import TYPE_CHECKING

from didsemver.entrypoints.tui.framebuffer.ansi_palette import FG_TEXT, RGB

if TYPE_CHECKING:
    from didsemver.entrypoints.tui.framebuffer.canvas2_d import Canvas2D


class Canvas2DFillRectMixin:
    """Behaviour mixin: `Canvas2D.fill_rect`."""

    def fill_rect(self: Canvas2D, wx: int, wy: int, w: int, h: int, bg: RGB) -> None:  # type: ignore[misc]
        for dy in range(h):
            for dx in range(w):
                self.put(wx + dx, wy + dy, " ", FG_TEXT, bg, False)
