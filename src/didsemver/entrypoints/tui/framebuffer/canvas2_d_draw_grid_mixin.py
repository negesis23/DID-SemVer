from __future__ import annotations

from typing import TYPE_CHECKING

from didsemver.entrypoints.tui.framebuffer.ansi_palette import BG_DEEP, GRID_DOT

if TYPE_CHECKING:
    from didsemver.entrypoints.tui.framebuffer.canvas2_d import Canvas2D


class Canvas2DDrawGridMixin:
    """Behaviour mixin: `Canvas2D.draw_grid`."""

    def draw_grid(self: Canvas2D, top_margin: int = 3, bottom_margin: int = 6) -> None:  # type: ignore[misc]
        for sy in range(top_margin, self.view_h - bottom_margin):
            wy = sy + self.cam_y
            for sx in range(self.view_w):
                if (sx + self.cam_x) % 6 == 0 and wy % 3 == 0:
                    self.cells[sy][sx] = ("·", GRID_DOT, BG_DEEP, False)
